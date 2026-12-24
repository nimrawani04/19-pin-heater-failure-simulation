from sweep import case,ProcessPoolExecutor,Path
def retry(t):
    f,n=t
    folder=Path('refine_final')/str(n)
    folder.mkdir(parents=True,exist_ok=True)
    try:
        r=case((f,'compensated',folder,n))
        return f,n,r[0][3]
    except ArithmeticError as e:return f,n,str(e)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=10) as p:
        for x in p.map(retry,[(f,n) for n in (20,40) for f in (5,12,16,17,18)]):print(x,flush=True)
