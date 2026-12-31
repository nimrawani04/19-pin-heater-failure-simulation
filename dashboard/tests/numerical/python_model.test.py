"""Compare Python samples against the exact JavaScript module used by index.html."""
import json
import math
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import csv

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from nacie import simulate

script = """
const {simulate}=require('./src/cooling/thermal.js');
const run=simulate(JSON.parse(process.argv[1])), s=run.settings;
console.log(JSON.stringify(run.samples.map(r=>[r.t,s.electrical,s.active,r.pickup,r.rise,r.outlet,
 r.mean,s.activeCount?r.on.wall:null,s.off.length?r.off.wall:null,r.coolantJ,r.storedJ,r.residual])));
"""
for flow, off in [(2.56, []), (1.31, [3,5]), (0, [3]), (4, list(range(1,20))), (.15,[1])]:
    args = dict(flow=flow, off=off, duration=1.037)
    expected = json.loads(subprocess.check_output(["node","-e",script,json.dumps(args)],cwd=ROOT))
    actual = list(simulate(**args))
    assert len(actual) == len(expected)
    for row, reference in zip(actual, expected):
        assert row["flow_kg_s"] == flow and row["off_ids"] == ("|".join(map(str,off)) or "none")
        measurements = (value for key,value in row.items() if key not in {"flow_kg_s","off_ids"})
        for value, target in zip(measurements, reference, strict=True):
            assert value is target if target is None else math.isclose(value,target,rel_tol=1e-10,abs_tol=1e-7)

with TemporaryDirectory() as directory:
    output = Path(directory) / "case.csv"
    command = [sys.executable,"-m","nacie","--flow","1.31","--off","3","5","--csv",str(output)]
    subprocess.run(command,check=True,cwd=ROOT,capture_output=True)
    with output.open() as source:
        rows = list(csv.DictReader(source))
    assert len(rows)==101 and float(rows[-1]["time_s"])==10
    assert subprocess.run(command,cwd=ROOT,capture_output=True).returncode!=0
    for flags in [["--off","20"],["--duration","0"],["--flow","nan"]]:
        assert subprocess.run(command[:3]+flags,cwd=ROOT,capture_output=True).returncode!=0
print("Passed Python model parity, CLI validation and CSV checks.")
