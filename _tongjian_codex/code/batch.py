import os,sys,json;os.chdir('/home/user/tj')
from seg3 import *
W="/mnt/project-files/一孔学-内-自媒体/评审/2026-12-04-通鉴样板/工作/"
rows=[l.split('\t') for l in open(W+'lu.tsv',encoding='utf-8').read().split('\n')[1:] if l.count('\t')>=2]
exp={r[0]+r[1]:len(r[2].replace('|','')) for r in rows}
res={}
for pg in range(13,47):
    a=load(pg); G=layout(a)
    for side in 'RL':
        key=f'{pg}{side}'
        if key not in exp: continue
        g=G[side]; slot=(g['b']-g['t'])/20
        cols=[segcol(a,g['t'],g['b'],x0,x1,slot,135)[0] for x0,x1 in g['cols']]
        n=sum(map(len,cols)); res[key]=dict(g={k:(v if not isinstance(v,(np.floating,np.integer)) else float(v)) for k,v in g.items()},cols=[[list(map(int,b)) for b in c] for c in cols])
        print(key,exp[key],n,'OK' if n==exp[key] else 'XX',[len(c) for c in cols],flush=True)
json.dump(res,open('seg_all.json','w'))
