import json,numpy as np
from PIL import Image
exec(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixbox.py').read().split("st={'down'")[0].split("ALL=")[0])
def prof(k,x0,w):
    im=ink(k); p=im[:,int(x0+w*.15):int(x0+w*.85)].mean(1)
    return np.convolve(p,np.ones(5)/5,mode='same')
def fit(k,ix,bx):
    x0=min(bx[i][1] for i in ix); w=max(bx[i][3] for i in ix)
    t=min(bx[i][2] for i in ix); b=max(bx[i][2]+bx[i][4] for i in ix); n=len(ix); p=(b-t)/n
    pr=prof(k,x0,w); H=len(pr); best=None
    for q in np.arange(p*.9,p*1.3,p*.01):
        for s0 in np.arange(t-p*.3,t+p*.3,1):
            if s0<0 or s0+n*q>=H: continue
            seps=[pr[int(s0+j*q)] for j in range(n+1)]
            sc=np.mean(seps)
            if best is None or sc<best[0]: best=(sc,s0,q)
    return best,t,p
if __name__=='__main__':
    import random
    R=[]
    for sid in random.Random(3).sample(sorted(O['句']),60):
        bx=O['句'][sid]
        for k,ix in groups(bx):
            if len(ix)<3: continue
            (sc,s0,q),t,p=fit(k,ix,bx); R.append((sid,len(ix),round(q/p,3),round(s0-t)))
    print(R[:40]); qs=[r[2] for r in R]; print(np.percentile(qs,[10,50,90]))
