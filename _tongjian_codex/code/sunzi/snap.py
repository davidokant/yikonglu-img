import json,numpy as np
exec(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fit.py').read().split("if __name__")[0])
O=json.load(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixed.json'))
def grp(bx):
    g=[]
    for i,x in enumerate(bx):
        if g and g[-1][0]==x[0]:
            p=bx[g[-1][1][-1]]
            if abs((p[1]+p[3]/2)-(x[1]+x[3]/2))<x[3]*.6 and -3<=x[2]-(p[2]+p[4])<x[4]*1.5: g[-1][1].append(i); continue
        g.append((x[0],[i]))
    return g
for sid,bx in O['句'].items():
    for k,ix in grp(bx):
        x0=min(bx[i][1] for i in ix); w=max(bx[i][3] for i in ix); pr=prof(k,x0,w); H=len(pr)
        t=bx[ix[0]][2]; b=bx[ix[-1]][2]+bx[ix[-1]][4]; q=(b-t)/len(ix); r=int(q*.22)
        def snap(y):
            a=max(0,int(y)-r); c=min(H-1,int(y)+r); seg=pr[a:c+1]; return a+int(np.argmin(seg+np.abs(np.arange(a,c+1)-y)/q*0.05))
        ys=[bx[i][2] for i in ix]+[b]
        ys=[snap(y) for y in ys]
        if any(ys[j+1]-ys[j]<q*.6 for j in range(len(ix))): continue
        for j,i in enumerate(ix): bx[i][2]=float(ys[j]); bx[i][4]=float(ys[j+1]-ys[j])
json.dump(O,open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixed.json','w'),ensure_ascii=False,separators=(',',':'))
