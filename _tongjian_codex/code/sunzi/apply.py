import json,numpy as np,sys
sys.argv=['x'];exec(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fit.py').read().split("if __name__")[0])
def fit2(k,ix,bx):
    x0=min(bx[i][1] for i in ix); w=max(bx[i][3] for i in ix)
    t=min(bx[i][2] for i in ix); b=max(bx[i][2]+bx[i][4] for i in ix); n=len(ix); p=(b-t)/n
    pr=prof(k,x0,w); H=len(pr); best=None
    for q in np.arange(p*.92,p*1.25,p*.01):
        for s0 in np.arange(t-p*.6,t+p*.6,1):
            if s0<0 or s0+n*q>=H-1: continue
            seps=[pr[int(s0+j*q)] for j in range(n+1)]
            inside=pr[int(s0):int(s0+n*q)].mean()
            sc=np.mean(seps)-0.15*inside+abs(q-p)/p*0.02
            if best is None or sc<best[0]: best=(sc,s0,q)
    return best
N={};ch=0
for sid,bx in O['句'].items():
    bx=[list(b) for b in bx]
    for k,ix in groups(bx):
        r=fit2(k,ix,bx)
        if not r: continue
        _,s0,q=r
        for j,i in enumerate(ix):
            ny=round(s0+j*q,1)
            if abs(ny-bx[i][2])>2 or abs(q-bx[i][4])>2: ch+=1
            bx[i][2]=ny; bx[i][4]=round(q,1)
    N[sid]=bx
O['句']=N; print('changed boxes',ch)
json.dump(O,open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixed.json','w'),ensure_ascii=False,separators=(',',':'))
