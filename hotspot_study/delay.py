"""Transport delay on the thermal voltage cap alone, electrical regulation instantaneous."""
from study import *
from collections import deque
import study
class Delay(Governor):
    def circuit(self,state,opened,compensate):
        v,a,r,s=AxialBundle.circuit(self,state,opened,compensate)
        self.queue.append(super().circuit(state,opened,compensate)[0])
        v=min(v,self.queue.popleft())
        return v,[v/x if i not in opened else 0 for i,x in enumerate(r,1)],r,s
def trial(args):
    f,delay,n=args
    if n not in warm:
        obj=Loop(MIXING,False,CELLS)
        for it in range(-2500*n,-200*n): obj.step(it/n,1/n,set(),True)
        warm[n]=obj
    obj=copy.deepcopy(warm[n])
    b=obj.bundle=Delay(CELLS,mixing=MIXING)
    b.limit=500
    b.queue=deque([100.]*round(n*delay))
    opened=set(DEFAULT_ORDER[:f])
    peak=above=energy=0
    for it in range(-200*n,4000*n):
        b.flow=obj.m
        peak=max(peak,max(obj.y[:SIZE]))
        above+=max(obj.y[:SIZE])>500
        row=obj.step(it/n,1/n,opened,True)
        energy+=row[8]/n
    return [f,delay,n,max(peak,max(obj.y[:SIZE])),above/n,energy/4200]
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=10) as pool,open(root/'delay.csv','w',newline='') as fo:
        w=csv.writer(fo)
        w.writerow(['failed','delay_s','steps_s','peak_C','above500_s','mean_kW'])
        for row in pool.map(trial,[(f,d,20) for f in (5,12,18) for d in (.2,.5,1,2)]+[(18,1,40),(18,2,40)]):
            print(row,flush=True)
            w.writerow(row)
            fo.flush()
