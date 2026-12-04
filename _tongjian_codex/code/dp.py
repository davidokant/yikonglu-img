import numpy as np
def label(scores,N,P=25,th=27,cap=70):
    f=np.clip(np.array(scores,float),0,cap)-th
    n=len(f); INF=1e18
    # V[i][k][s]: best total after i slots, k bigs, last state s
    V=np.full((n+1,N+2,2),INF); V[0,0,0]=0; B=np.zeros((n+1,N+2,2),np.int8)
    for i in range(n):
        for k in range(min(i,N)+1):
            for s in (0,1):
                v=V[i,k,s]
                if v>=INF: continue
                # next small
                c=v+(P if s==1 else 0)
                if c<V[i+1,k,0]: V[i+1,k,0]=c; B[i+1,k,0]=s
                if k<N:
                    c=v-f[i]+(P if s==0 and i>0 else 0)
                    if c<V[i+1,k+1,1]: V[i+1,k+1,1]=c; B[i+1,k+1,1]=s
    s=0 if V[n,N,0]<=V[n,N,1] else 1; k=N; lab=[0]*n
    for i in range(n,0,-1):
        lab[i-1]=s; ps=B[i,k,s]
        if s==1: k-=1
        s=ps
    return lab
