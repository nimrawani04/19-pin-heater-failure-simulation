"""Check the included default results against OpenModelica and energy identities."""
from pathlib import Path
import csv
def read(path):
    with Path(path).open() as file:
        return list(csv.DictReader(file))
ref=read('reference/openmodelica_pins.csv')
py=read('results/pins.csv')
assert len(ref)==len(py)==760
for a,b in zip(ref,py):
    assert all(a[k]==b[k] for k in ['failed','mode','pin','open','time_s'])
for col in ['Tlower_C','Tmiddle_C','Tupper_C','LBE_lower_C','LBE_middle_C','LBE_upper_C','I_A','P_W']:
    error=max(abs(float(a[col])-float(b[col])) for a,b in zip(ref,py))
    print(col,'max absolute difference',error)
    assert error<0.001
for name in ['ADP00','ADP06','ADP06_replay','fixed','compensated']:
    data=read('loop_results/'+name+'.csv')
    assert len(data)==4501
    assert all(float(r['flow_kg_s'])>0 and abs(float(r['residual_W']))<.001 for r in data)
    assert all(abs(float(r['V'])*float(r['A'])-float(r['electric_kW'])*1000)<.001 for r in data)
    print(name,'maximum active outlet degC',max(float(r['active_out_C']) for r in data),
          'samples exceeding wall curve',sum(int(r['over550']) for r in data))
print('Passed')
