import numpy as np,sys,json
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=0.5
def load(p):
    im=Image.open(f'cw1/cw_c01_p{p:03d}.jpg').convert('L'); W,H=im.size
    return np.asarray(im.resize((int(W*S),int(H*S))),dtype=np.float32)
def best(v,lo,hi,n=1,sep=20):
    out=[];v=v.copy()
    for _ in range(n):
        i=lo+int(np.argmax(v[lo:hi])); out.append((i,float(v[i]))); v[max(0,i-sep):i+sep]=0
    return out
def fitp(sm,inner,sgn):
    sm2=np.convolve(sm,np.ones(31)/31,mode='same')
    bp=None
    for p in np.arange(100,130,0.2):
        for off in np.arange(2,22,1):
            xs=[inner+sgn*(off+k*p) for k in range(11)]
            if min(xs)<5 or max(xs)>=len(sm)-5: continue
            sc=np.mean([sm[int(x)] for x in xs])-np.mean([sm2[int((xs[k]+xs[k+1])/2)] for k in range(10)])
            if bp is None or sc<bp[0]: bp=(sc,p,off)
    return bp
def fitl(lv,inner,sgn):
    bp=None
    for p in np.arange(105,125,0.2):
        for off in np.arange(-4,22,1):
            xs=[inner+sgn*(off+k*p) for k in range(1,11)]
            if min(xs)<5 or max(xs)>=len(lv)-5: continue
            sc=np.mean([lv[int(round(x))] for x in xs])
            if bp is None or sc>bp[0]: bp=(sc,p,off)
    return bp
def layout(a):
    h,w=a.shape; ink=a<130
    op=nd.binary_opening(ink[int(h*.3):int(h*.8)],structure=np.ones((60,1))).mean(0)
    c=sorted(best(op,int(w*.44),int(w*.54),2,15)); Li,Ri=c[0][0],c[1][0]
    g={}
    for side,inner,sgn,xa,xb in [('R',Ri,1,Ri+20,int(w*.93)),('L',Li,-1,int(w*.07),Li-20)]:
        hz=nd.binary_opening(ink[:,xa:xb],structure=np.ones((1,150))).mean(1)
        t=best(hz,int(h*.12),int(h*.4))[0][0]; b=best(hz,t+1540,min(h-5,t+1720))[0][0]
        A=a[t+10:b-10]; I=A<135
        thin=(A<np.roll(A,4,1)-15)&(A<np.roll(A,-4,1)-15)
        tl=nd.binary_dilation(nd.binary_opening(thin,structure=np.ones((15,1))),structure=np.ones((1,3)))
        I=I&~tl
        prof=np.convolve(I.mean(0),np.ones(21)/21,mode='same')
        p=115.0; bp=None
        for off in range(-6,32):
            cs=[inner+sgn*(off+(k+0.5)*p) for k in range(10)]
            if min(cs)<60 or max(cs)>=w-60: continue
            sc=np.mean([prof[int(c)] for c in cs])
            if bp is None or sc>bp[0]: bp=(sc,off)
        sc,off=bp
        cs=[inner+sgn*(off+(k+0.5)*p) for k in range(10)]
        xx=np.arange(w)
        for it in range(3):
            nc=[]
            for c in cs:
                lo,hi=int(c-0.42*p),int(c+0.42*p); wgt=I[:,lo:hi].sum(0).astype(float)
                nc.append(c if wgt.sum()<50 else float(np.clip((wgt*xx[lo:hi]).sum()/wgt.sum(),c-15,c+15)))
            cs=nc
        c0=[inner+sgn*(off+(k+0.5)*p) for k in range(10)]
        ks=np.arange(10); ys=np.array(cs)
        sl=[(ys[j]-ys[i])/(j-i) for i in range(10) for j in range(i+1,10)]
        bb=float(np.median(sl)); aa=float(np.median(ys-bb*ks))
        if not (110<=abs(bb)<=120): bb=sgn*p; aa=float(np.median(ys-bb*ks))
        ci=np.convolve(I.mean(0),np.ones(5)/5,mode='same')
        # DP: 11 gutters, spacing 106..124, first gutter near inner
        if sgn==1: st=range(inner+3,inner+45)
        else: st=range(inner-45,inner-3)
        INF=1e9
        cost={x:ci[x] for x in st}; back=[{}]
        layers=[cost]
        for k in range(10):
            prev=layers[-1]; cur={}; bk={}
            for x,cv in prev.items():
                for d in range(106,125):
                    y=x+sgn*d
                    if y<3 or y>=w-3: continue
                    c=cv+ci[y]+0.0004*abs(d-115)
                    if c<cur.get(y,INF): cur[y]=c; bk[y]=x
            layers.append(cur); back.append(bk)
        y=min(layers[-1],key=layers[-1].get); gs=[y]
        for k in range(10,0,-1): y=back[k][y]; gs.append(y)
        gs=sorted(gs)
        cols=[(gs[k],gs[k+1]) for k in range(10)][::-1]
        p=float(np.mean(np.diff(gs)))
        g[side]=dict(sc=sc,t=t,b=b,inner=inner,p=p,off=off,cols=cols)
    return g
PR=dict(w=.3,lo=25,k=.55,r=.18,bw=.14,ml=.45,sl=.3,dl=.2)
def segcol(a,t,b,x0,x1,slot,thr):
    cw=x1-x0; m=int(cw*.07)
    A=a[t+4:b-4,int(x0)+m:int(x1)-m]; c=A<thr
    wide=nd.binary_opening(c,structure=np.ones((1,5)))   # horizontal run >=5 px
    thin=c&~nd.binary_dilation(wide,structure=np.ones((1,3)))
    c=c&~nd.binary_dilation(nd.binary_opening(thin,structure=np.ones((25,1))),structure=np.ones((1,3)))
    c=c&~nd.binary_dilation(nd.binary_opening(c,structure=np.ones((1,60))),structure=np.ones((3,1)))
    c=nd.binary_opening(c,structure=np.ones((2,2)))
    hh,ww=c.shape
    E=int(PR['bw'])
    e=nd.binary_erosion(c,structure=np.ones((E,E)))
    pap=np.percentile(A,90); ink_=np.percentile(A,1)
    c2=(A<pap-PR['k']*(pap-ink_))&c
    e=nd.binary_erosion(c2,structure=np.ones((E,E)))
    es=e.sum(1); win=np.convolve(es,np.ones(int(slot*PR['w'])),mode='same')
    lab_,nl_=nd.label(win>=PR['lo'])
    big=np.zeros(hh,bool)
    for q in range(1,nl_+1):
        msk=lab_==q
        if win[msk].max()>=PR['ml']: big|=msk&c.any(1)
    runs=[]
    # big runs: contiguous big rows (bridge gaps < 0.25 slot)
    ys=np.where(big)[0]; segs=[]
    for y in ys:
        if segs and y-segs[-1][1]<=PR['r']*slot: segs[-1][1]=y+1
        else: segs.append([y,y+1])
    rowink=c.any(1); ext=int(PR['dl']*slot)
    for sg in segs:
        k=0
        while k<ext and sg[0]>0 and rowink[sg[0]-1]: sg[0]-=1;k+=1
        k=0
        while k<ext and sg[1]<hh and rowink[sg[1]]: sg[1]+=1;k+=1
    fin=[]
    rp=np.convolve(c.sum(1).astype(float),np.ones(3)/3,mode='same')
    for y0,y1 in segs:
        L=y1-y0
        if L<0.3*slot: continue
        n0=max(1,int(round((L+PR['sl']*slot)/slot))); bestf=None
        for n in {max(1,n0-1),n0,n0+1}:
            for pp in np.arange(0.82*slot,1.06*slot,0.5):
                span=n*pp
                if abs(span-L)>0.45*slot: continue
                for s0 in np.arange(y0-(span-L)-2 if span>L else y0-2, y0+3 if span>L else y0+(L-span)+3,1.0):
                    cs=[int(round(s0+q*pp)) for q in range(1,n)]
                    if cs and (min(cs)<0 or max(cs)>=hh): continue
                    sc=(np.mean([rp[x] for x in cs]) if cs else 0)+0.15*abs(span-L)
                    if bestf is None or sc<bestf[0]: bestf=(sc,n,pp,s0)
        if bestf is None: fin.append((y0,y1)); continue
        _,n,pp,s0=bestf
        cs=[y0]+[int(round(s0+q*pp)) for q in range(1,n)]+[y1]
        fin+=[(cs[q],cs[q+1]) for q in range(n)]
    boxes=[]
    for i,j in fin:
        sub=c[i:j]; ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
        if len(ys)==0: continue
        boxes.append((x0+m+xs[0],t+4+i+ys[0],xs[-1]-xs[0]+1,ys[-1]-ys[0]+1))
    return boxes,runs
def run(p,side,thr=135):
    a=load(p); g=layout(a)[side]; slot=(g['b']-g['t'])/20
    allb=[]
    for k,(x0,x1) in enumerate(g['cols']):
        bx,_=segcol(a,g['t'],g['b'],x0,x1,slot,thr); allb.append(bx)
    return a,g,allb
if __name__=='__main__':
    p=int(sys.argv[1]); side=sys.argv[2]
    a,g,allb=run(p,side)
    print(p,side,'p',round(g['p'],1),'t,b',g['t'],g['b'],'per col',[len(x) for x in allb],'sum',sum(map(len,allb)))
    im=Image.fromarray(a.astype('uint8')).convert('RGB'); d=ImageDraw.Draw(im)
    for x0,x1 in g['cols']: d.rectangle([x0,g['t'],x1,g['b']],outline=(0,150,255),width=2)
    for col in allb:
        for x,y,w,h in col: d.rectangle([x,y,x+w,y+h],outline=(255,0,0),width=3)
    xa=int(min(c[0] for c in g['cols']))-20; xb=int(max(c[1] for c in g['cols']))+20
    im=im.crop((xa,g['t']-20,xb,g['b']+20)); im.resize((900,int(im.size[1]*900/im.size[0]))).save(f'sg{p}{side}.jpg')
