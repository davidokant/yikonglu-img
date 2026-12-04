import json,sys,numpy as np
from PIL import Image
D='/mnt/project-files/一孔学-内-自媒体/数据/网站素材/_孙子/'
O=json.load(open(D+'原页逐字框.json'))
C={}
def ink(k):
    if k not in C: C[k]=np.asarray(Image.open(f'/home/user/yikonglu-img/sunzi/yb/{k}.webp').convert('L'))<120
    return C[k]
def groups(bx):
    g=[]
    for i,x in enumerate(bx):
        if g and g[-1][0]==x[0] and abs((bx[g[-1][1][-1]][1]+bx[g[-1][1][-1]][3]/2)-(x[1]+x[3]/2))<x[3]*.6 and -3<=x[2]-(bx[g[-1][1][-1]][2]+bx[g[-1][1][-1]][4])<x[4]*1.5: g[-1][1].append(i)
        else: g.append((x[0],[i]))
    return g
ALL={k:[list(x) for x in v] for k,v in O['句'].items()}
st={'down':0,'up':0,'n':0}; log=[]
for sid,bx in O['句'].items():
    bx=[list(b) for b in bx]
    for k,ix in groups(bx):
        im=ink(k); H=im.shape[0]
        x0=min(bx[i][1] for i in ix); w=max(bx[i][3] for i in ix)
        band=im[:,int(x0+w*.3):int(x0+w*.7)].mean(1)>0.04
        t=min(bx[i][2] for i in ix); b=max(bx[i][2]+bx[i][4] for i in ix); p=(b-t)/len(ix)
        gap=max(3,int(p*.10)); cap=p*.75
        def run_end(y,dirn):
            # from row y, follow inked rows allowing small gaps; return end row
            yy=int(y); miss=0; last=yy
            while 0<=yy<H and abs(yy-y)<cap:
                if band[yy]: last=yy; miss=0
                else:
                    miss+=1
                    if miss>gap: break
                yy+=dirn
            return last
        nb,nt=b,t
        if band[max(0,min(H-1,int(b)-3)):int(b)+1].any():
            e=run_end(b,1)
            if e>b: nb=e+3
        if nb!=b:
            oth=[o for o2,bb in ALL.items() if o2!=sid for o in bb if o[0]==k and o[1]<x0+w*.8 and o[1]+o[3]>x0+w*.2 and o[2]<nb and o[2]+o[4]>b+2]
            if oth: nb=min(nb,min(o[2] for o in oth)-1)
        if nb>b+2:
            st['down']+=nb!=b; st['up']+=nt!=t
            q=(nb-nt)/len(ix)
            for j,i in enumerate(ix): bx[i][2]=round(nt+j*q,1); bx[i][4]=round(q,1)
            log.append((sid,k,round(t),round(b),round(nt),round(nb)))
        st['n']+=1
    O['句'][sid]=bx
print(st); json.dump(log,open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/log.json','w'))
json.dump(O,open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixed.json','w'),ensure_ascii=False,separators=(',',':'))
