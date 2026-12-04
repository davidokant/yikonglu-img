import json,numpy as np,sys
exec(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fit.py').read().split("if __name__")[0])
A=json.load(open(D+'原页逐字框.json'))['句'];B=json.load(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixed.json'))['句']
def m(S):
    ends=[];seps=[]
    for sid,bx in S.items():
        for k,ix in groups(bx):
            x0=min(bx[i][1] for i in ix); w=max(bx[i][3] for i in ix); pr=prof(k,x0,w)
            ys=[bx[i][2] for i in ix]+[bx[ix[-1]][2]+bx[ix[-1]][4]]
            v=[pr[min(len(pr)-1,int(y))] for y in ys]; ends.append(v[-1]); seps+=v
    ends=np.array(ends); return round(float(np.mean(seps)),4), round(float(np.mean(ends)),4), int((ends>0.15).sum()), len(ends)
print('before',m(A)); print('after',m(B))
