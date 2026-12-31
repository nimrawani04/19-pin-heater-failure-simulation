"""Offline planning checks. Python 3.10+ standard library, no browser or installation.

python study.py                         # check source values and compare example masks
python study.py --off 1 2 3 --k 4       # custom counterfactual
python study.py --csv results/new_comparisons.csv   # 19 singles, 171 pairs and selected masks

Numerical inputs are from the supplied Marinari et al. paper, Figure 16 and
Tables 1-3. Candidates below are proposed policies, not experimental settings.
"""
import argparse
import csv
import itertools
import math
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent / "data"
W = dict(zip(("S2", "S5", "S22", "S26", "S33"), (.058, .058, .346, .179, .359)))
ROWS = ((11,12,13), (10,3,4,14), (9,2,1,5,15), (8,7,6,16), (19,18,17))
# Integer half-pitch coordinates, with the vertical unit equal to sqrt(3)/2 pitches.
XY = {pin: (2*i-len(row)+1, j-2) for j,row in enumerate(ROWS) for i,pin in enumerate(row)}
PINS = tuple(range(1,20))
BASE = 30 / 19
AREA = math.pi * .00655 * .600
CAP = 1000 * AREA  # kW. Same illustrative limit as model.js.


def read(name):
    with (ROOT/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def cp(T):
    # OECD/NEA 2015 Table 2.19.3, T in kelvin. Strict range for this example.
    if not 400 <= T <= 1100:
        raise ValueError("Temperature outside liquid LBE heat capacity range")
    return 164.8 - .0394*T + 1.25e-5*T*T - 4.56e5/(T*T)


def weighted(values):
    if not set(W) <= values.keys():
        return None
    return sum(W[s]*values[s] for s in W)


def rms(values):
    return math.sqrt(fmean(v*v for v in values))


def audit():
    readings = read("figure16.csv")
    states = read("steady.csv")
    assert len(readings) == 50 and len(states) == 4
    assert {int(r["tc"]) for r in readings} == set(range(1,55)) - {9,22,35,48}
    assert math.isclose(sum(W.values()), 1)
    for key in ("experiment_C", "paper_CFD_C"):
        v = {z: {r["passage"]: float(r[key]) for r in readings
                 if r["plane"]==z and r["group"]=="coolant"} for z in "ABC"}
        A,B,C = [weighted(v[z]) for z in "ABC"]
        assert B is None
        rise = (C-A) * 600/524
        tin = A - rise*38/600
        tout = C + rise*38/600
        naive = (fmean(v["C"].values())-fmean(v["A"].values()))*600/524
        print(f"{key}: A={A:.4f}, B=missing S26, C={C:.4f}, inlet={tin:.4f}, "
              f"outlet={tout:.4f}, rise={rise:.4f} K, unweighted rise={naive:.4f} K")
        if key == "experiment_C":
            ref = states[0]
            assert (ref["case"],ref["regime"]) == ("ADP00","assisted")
            assert round(rise,1) == float(ref["rise_K"])
            T = 273.15 + (tin+tout)/2
            heat = float(ref["flow_kg_s"])*cp(T)*rise
            print(f"cp={cp(T):.4f} J/kg/K, Q={heat:.2f} W, "
                  f"residual={heat-float(ref['Qeff_W']):+.2f} W")
    for kind in ("coolant","wall","all"):
        e = [float(r["paper_CFD_C"])-float(r["experiment_C"]) for r in readings
             if kind=="all" or kind==r["group"]]
        print(f"Fig 16 {kind}, n={len(e)}, bias={fmean(e):+.3f}, RMS={rms(e):.3f}, "
              f"max abs={max(map(abs,e)):.3f} K")
    for r in states:
        n = int(r["active_count"])
        nominal, effective, pre = [float(r[key]) for key in ("Pnom_W","Qeff_W","Qpre_W")]
        print(r["case"],r["regime"],f"effective fraction={effective/nominal:.4f}, "
              f"unassigned={nominal-effective-pre:.0f} W, "
              f"nominal/effective average flux={nominal/n/AREA/1000:.2f}/"
              f"{effective/n/AREA/1000:.2f} kW/m2")


def d2(a,b):
    x,y = XY[a]
    u,v = XY[b]
    return (x-u)**2 + 3*(y-v)**2


TRIS = [t for t in itertools.combinations(PINS,3)
        if all(d2(i,j)==4 for i,j in itertools.combinations(t,2))]


def allocate(off, policy, k=3):
    """Allocate simultaneously, preserving ties. Saturated shares spill to all with room."""
    off = set(off)
    if not off <= set(PINS) or k < 1:
        raise ValueError("Use pin IDs 1..19 and positive k")
    live = [i for i in PINS if i not in off]
    p = {i: BASE if i in live else 0. for i in PINS}
    if not live or policy=="none":
        return p
    weights = dict.fromkeys(live,0.)
    for j in sorted(off):
        edge = sorted(d2(i,j) for i in live)[min(k,len(live))-1]
        raw = {}
        for i in live:
            distance2 = d2(i,j)
            raw[i] = {"equal":1., "nearest":float(distance2<=edge),
                      "idw2":1/distance2, "blend":float(distance2<=edge)}[policy]
        norm = sum(raw.values())
        for i in live:
            share = raw[i]/norm
            if policy=="blend":
                share = .5*share+.5/len(live)
            weights[i] += share
    remaining = BASE*len(off)
    free = set(live)
    while remaining > 1e-10 and free:
        wsum = sum(weights[i] for i in free)
        budget = remaining
        for i in sorted(free):
            desired = budget*(weights[i]/wsum if wsum else 1/len(free))
            take = min(CAP-p[i],desired)
            p[i] += take
            remaining -= take
        free = {i for i in free if p[i]<CAP-1e-12}
    return p


def compare(off,k):
    off = sorted(set(off))
    for method in ("none","equal","nearest","idw2","blend"):
        p = allocate(off,method,k)
        total = sum(p.values())
        expected = BASE*(19-len(off)) if method=="none" else min(30.,CAP*(19-len(off)))
        assert math.isclose(total,expected,abs_tol=1e-9)
        assert all(p[i]==0 for i in off) and all(0<=w<=CAP+1e-12 for w in p.values())
        # A purely geometric diagnostic. Triangles overlap and omit the boundary.
        error = rms([fmean(p[i] for i in t)/BASE-1 for t in TRIS])
        yield {"off":" ".join(map(str,off)), "policy":method, "k":k,
               "total_kW":round(total,8), "shortfall_kW":round(max(0,30-total),8),
               "peak_kW":round(max(p.values()),8), "tri_rms_pct":round(100*error,6),
               **{f"P{i}_kW":round(p[i],9) for i in PINS}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--off", nargs="*", type=int, choices=PINS)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--csv", type=Path, help="Write a new CSV. Existing files are preserved.")
    args = parser.parse_args()
    if args.k<1:
        parser.error("k must be at least 1")
    assert len(TRIS)==24
    assert sum(d2(1,j)==4 for j in PINS)==6
    assert sum(d2(11,j)==4 for j in PINS)==3
    assert sum(d2(18,j)==4 for j in PINS)==4
    audit()
    examples = [(),(1,),(11,),(18,),(1,2,3),(9,13,17),PINS[7:],PINS[2:],PINS[1:],PINS]
    if args.off is not None:
        examples = [tuple(args.off)]
    for mask in examples:
        print("Off",mask or "none")
        for row in compare(mask,args.k):
            print("  {policy:8s} total {total_kW:7.3f} peak {peak_kW:6.3f} "
                  "triangle RMS {tri_rms_pct:7.3f}%".format(**row))
    if args.csv:
        masks = list(examples)
        if args.off is None:
            for n in (1,2):
                masks.extend(itertools.combinations(PINS,n))
        masks = list(dict.fromkeys(masks))
        with args.csv.open("x",encoding="utf-8",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(next(compare([],args.k))))
            writer.writeheader()
            for mask in masks:
                writer.writerows(compare(mask,args.k))
        print(f"Wrote {len(masks)} masks x 5 methods to {args.csv}")


if __name__ == "__main__":
    main()
