import numpy as np,json,sys
from scipy import ndimage as nd
from seg3 import load,layout
def colmask(a,t,b,x0,x1):
    x0,x1=int(min(x0,x1)),int(max(x0,x1)); m=int((x1-x0)*.07)
    A=a[t+4:b-4,x0+m:x1-m]
    pap=np.percentile(A,90); ink_=np.percentile(A,1)
    c=A<pap-0.45*(pap-ink_)
    wide=nd.binary_opening(c,structure=np.ones((1,5)))
    thin=c&~nd.binary_dilation(wide,structure=np.ones((1,3)))
    c=c&~nd.binary_dilation(nd.binary_opening(thin,structure=np.ones((25,1))),structure=np.ones((1,3)))
    c=c&~nd.binary_dilation(nd.binary_opening(c,structure=np.ones((1,60))),structure=np.ones((3,1)))
    c=nd.binary_opening(c,structure=np.ones((2,2)))
    e=nd.binary_erosion(c,structure=np.ones((6,6)))
    return c,e,x0+m,t+4
def grid(c,slot):
    rp=np.convolve(c.sum(1).astype(float),np.ones(5)/5,mode='same'); H=len(rp); best=None
    for p in np.arange(.94*slot,1.06*slot,.25):
        for s in np.arange(-.35*slot,.35*slot,1.0):
            cs=[int(round(s+k*p)) for k in range(1,20)]
            if cs[-1]>=H or cs[0]<0: continue
            sc=np.mean([rp[x] for x in cs])+0.05*abs(s)
            if best is None or sc<best[0]: best=(sc,p,s)
    _,p,s=best
    return [(s+k*p,s+(k+1)*p) for k in range(20)]
def half(a,g):
    slot=(g['b']-g['t'])/20; out=[]
    for ci,(x0,x1) in enumerate(g['cols']):
        c,e,ox,oy=colmask(a,g['t'],g['b'],x0,x1)
        sl=grid(c,slot); es=e.sum(1).astype(float); H=len(es)
        for si,(y0,y1) in enumerate(sl):
            i0=max(0,int(y0+.1*slot)); i1=min(H,int(y1-.1*slot))
            out.append(dict(col=ci,slot=si,y0=y0+oy,y1=y1+oy,sc=float(es[i0:i1].sum()),ink=float(c[max(0,int(y0)):min(H,int(y1))].sum())))
    return out
if __name__=='__main__':
    W="/mnt/project-files/一孔学-内-自媒体/评审/2026-12-04-通鉴样板/工作/"
    rows=[l.split('\t') for l in open(W+'lu.tsv',encoding='utf-8').read().split('\n')[1:] if l.count('\t')>=2]
    exp={r[0]+r[1]:len(r[2].replace('|','')) for r in rows}
    pages=range(int(sys.argv[1]),int(sys.argv[2])+1); res={}
    for pg in pages:
        a=load(pg); G=layout(a)
        for side in 'RL':
            k=f'{pg}{side}'
            if k not in exp: continue
            g=G[side]; S=half(a,g); N=exp[k]
            sc=sorted([s['sc'] for s in S],reverse=True)
            mar=(sc[N-1]+1)/(sc[N]+1) if N<len(sc) else 99
            res[k]=dict(g={kk:(vv if not isinstance(vv,(np.floating,np.integer)) else float(vv)) for kk,vv in g.items()},slots=S,N=N)
            print(k,N,'kth',int(sc[N-1]),'next',int(sc[N]) if N<len(sc) else -1,'mar',round(mar,2),flush=True)
    json.dump(res,open(f'slots_{sys.argv[1]}_{sys.argv[2]}.json','w'))
