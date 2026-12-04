import numpy as np,json,sys
from seg3 import load,layout
from seg5 import colmask
TH,CAP,P,AL=27,70,25,0.5
def coldp(c,e,slot):
    H=c.shape[0]; st=2
    es=np.concatenate([[0],np.cumsum(e.sum(1))]).astype(float)
    rp=np.convolve(c.sum(1).astype(float),np.ones(5)/5,mode='same')
    rn=rp/ (np.percentile(rp,90)+1)*20   # cut cost scale
    pos=list(range(0,H+1,st)); 
    if pos[-1]!=H: pos.append(H)
    idx={p:i for i,p in enumerate(pos)}; n=len(pos)
    hs=[h for h in range(int(.8*slot),int(1.16*slot)+1,st)]
    INF=-1e18; K=21
    V=np.full((n,K,2),INF); V[0,0,0]=0; BK={}
    for i,p in enumerate(pos):
        for k in range(K):
            for s in (0,1):
                v=V[i,k,s]
                if v<=INF/2: continue
                for h in hs+([H-p] if 0<H-p<int(.8*slot) else []):
                    q=p+h
                    if q>H: continue
                    if q not in idx: q=min(H,(q//st)*st); 
                    j=idx.get(q); 
                    if j is None or j<=i: continue
                    cut=AL*rn[min(q,H-1)] if q<H else 0
                    a=int(p+.1*h); b=int(q-.1*h); sc=min(es[b]-es[a],CAP)-TH
                    # small/blank
                    w=v-cut-(P if s==1 else 0)
                    if w>V[j,k,0]: V[j,k,0]=w; BK[(j,k,0)]=(i,k,s)
                    if k<K-1 and q-p>=int(.8*slot):
                        w=v-cut+sc-(P if s==0 and p>0 else 0)
                        if w>V[j,k+1,1]: V[j,k+1,1]=w; BK[(j,k+1,1)]=(i,k,s)
    best={}; units={}
    for k in range(K):
        s=int(np.argmax(V[n-1,k])); v=V[n-1,k,s]
        if v<=INF/2: continue
        best[k]=v; u=[]; st_=(n-1,k,s)
        while st_[0]>0:
            pr=BK[st_]
            if st_[2]==1: u.append((pos[pr[0]],pos[st_[0]]))
            st_=pr
        units[k]=u[::-1]
    return best,units
def halfleaf(a,g,N):
    slot=(g['b']-g['t'])/20; cols=[]
    for x0,x1 in g['cols']:
        c,e,ox,oy=colmask(a,g['t'],g['b'],x0,x1); b,u=coldp(c,e,slot)
        cols.append((b,u,ox,oy,c.shape[1]))
    # knapsack
    D={0:(0,[])}
    for b,u,*_ in cols:
        ND={}
        for t,(v,ch) in D.items():
            for k,bv in b.items():
                if t+k>N: continue
                w=v+bv
                if t+k not in ND or w>ND[t+k][0]: ND[t+k]=(w,ch+[k])
        D=ND
    if N not in D: return None
    ch=D[N][1]; boxes=[]
    for (b,u,ox,oy,cw),k in zip(cols,ch):
        boxes.append([[int(ox),int(oy+y0),int(cw),int(y1-y0)] for y0,y1 in u[k]])
    return boxes
if __name__=='__main__':
    W="/mnt/project-files/一孔学-内-自媒体/评审/2026-12-04-通鉴样板/工作/"
    rows=[l.split('\t') for l in open(W+'lu.tsv',encoding='utf-8').read().split('\n')[1:] if l.count('\t')>=2]
    exp={r[0]+r[1]:len(r[2].replace('|','')) for r in rows}
    res={}
    for pg in range(int(sys.argv[1]),int(sys.argv[2])+1):
        a=load(pg); G=layout(a)
        for side in 'RL':
            k=f'{pg}{side}'
            if k not in exp: continue
            g=G[side]; bx=halfleaf(a,g,exp[k])
            res[k]=dict(g={kk:(vv if not isinstance(vv,(np.floating,np.integer)) else float(vv)) for kk,vv in g.items()},boxes=bx,N=exp[k])
            print(k,exp[k],[len(c) for c in bx] if bx else None,flush=True)
    json.dump(res,open(f'b6_{sys.argv[1]}_{sys.argv[2]}.json','w'))
