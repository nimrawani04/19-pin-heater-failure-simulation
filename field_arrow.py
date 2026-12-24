"""Read numeric columns from OpenModelica Web Arrow IPC results (no dependencies)."""
from pathlib import Path
import struct
def load(file):
    d=Path(file).read_bytes()
    def u(p):return struct.unpack_from('<I',d,p)[0]
    def q(p):return struct.unpack_from('<q',d,p)[0]
    def ptr(p):return p+u(p)
    def field(p,i):
        vt=p-struct.unpack_from('<i',d,p)[0]
        off=struct.unpack_from('<H',d,vt+4+2*i)[0]
        return p+off if off else 0
    p=0;tables=[]
    for table in range(4):
        batches=[]
        while True:
            assert d[p:p+4]==b'\xff'*4
            size=u(p+4);p+=8
            if not size:break
            meta=ptr(p);p+=size
            if d[field(meta,1)]==1:continue
            if d[field(meta,1)]==2: p+=q(field(meta,3));continue
            hdr=ptr(field(meta,2));n=q(field(hdr,0))
            region=ptr(field(hdr,2))
            bufs=[(p+q(j),q(j+8)) for j in range(region+4,region+4+16*u(region),16)]
            batches.append((n,bufs))
            p+=q(field(meta,3))
        tables.append(batches)
    names=[]
    for n,b in tables[0]:
        s=b[2][0]
        names.extend(d[s+u(b[1][0]+4*i):s+u(b[1][0]+4*i+4)].decode() for i in range(n))
    out={}
    for n,b in tables[3]:
        for i in range(len(b)//2):
            a,length=b[2*i+1]
            if length!=8*n:break
            out.setdefault(names[i],[]).extend(struct.unpack_from(f'<{n}d',d,a))
    return out
if __name__=='__main__':
    import sys
    a=load(sys.argv[1])
    print(len(a),len(a['time']),list(a)[:8],list(a)[-10:])

