"""Estimate CPU and RAM cost of a sparse temperature network on this PC.

This synthetic workload has the planned number of variables, with invented,
dimensionless coefficients and connectivity. It cannot predict temperatures.
Run with python research/pc_check.py, using NumPy, SciPy and psutil.
"""
import os
from statistics import median
from time import perf_counter

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
import psutil
import scipy
from scipy import sparse
from scipy.sparse.linalg import splu

WALLS, FLOW = 19, 54
N = WALLS + FLOW
MB = 1024**2


def network(layers):
    # A synthetic slice. Two wall contacts per stream and exchange with the
    # next and previous stream. These are generic links, not a pin map.
    block = np.eye(N)
    def link(a, b, weight):
        block[a, a] += weight
        block[b, b] += weight
        block[a, b] -= weight
        block[b, a] -= weight
    for j in range(FLOW):
        link(j + WALLS, (j+1) % FLOW + WALLS, 0.2)
        for i in (j % WALLS, (j+1) % WALLS):
            link(j + WALLS, i, 0.5)
    # Linear implicit step, with upstream advection and axial conduction.
    eye = sparse.eye(layers)
    upstream = sparse.eye(layers, k=-1)
    wall = sparse.diags([1.] * WALLS + [0.] * FLOW)
    fluid = sparse.eye(N) - wall
    return (sparse.kron(eye, sparse.csr_matrix(block), format="csc")
            + sparse.kron(eye-upstream, fluid, format="csc")
            + 0.1*sparse.kron(2*eye-upstream-upstream.T, wall, format="csc"))


def benchmark(layers):
    start = perf_counter()
    matrix = network(layers)
    lu = splu(matrix)
    setup = perf_counter()-start
    source = np.tile(np.r_[np.ones(WALLS), np.zeros(FLOW)], layers)
    source[::N] = 0.
    initial = lu.solve(source)
    residual = np.max(np.abs(matrix @ initial - source))
    assert residual < 1e-9 and np.all(np.isfinite(initial))
    trials = []
    for _ in range(5):
        x = initial
        start = perf_counter()
        for step in range(100):
            x = lu.solve(x + source)
        trials.append(perf_counter()-start)
        assert np.all(np.isfinite(x))
    mem = psutil.Process().memory_info()
    peak = getattr(mem, 'peak_wset', mem.rss)
    print(f"{layers:4} layers | {matrix.shape[0]:6} variables | "
          f"setup {1000*setup:.1f} ms | 100 steps {1000*median(trials):.1f} ms | "
          f"process peak to date {peak/MB:.1f} MiB | residual {residual:.2g}")


if __name__ == "__main__":
    print("Synthetic fixed-matrix test. No rendering, disk output or nonlinear iteration.")
    print("NumPy", np.__version__, "SciPy", scipy.__version__)
    for count in (20, 50, 100):
        benchmark(count)
