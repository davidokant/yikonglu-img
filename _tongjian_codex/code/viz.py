import json,sys,numpy as np
from PIL import Image,ImageDraw
from seg3 import load
from dp import label
f=sys.argv[1]; k=sys.argv[2]; r=json.load(open(f))[k]
pg=int(k[:-1]); a=load(pg); g=r['g']; S=r['slots']; lab=label([s['sc'] for s in S],r['N'])
im=Image.fromarray(a.astype('uint8')).convert('RGB'); d=ImageDraw.Draw(im)
for s,l in zip(S,lab):
    if not l: continue
    x0,x1=g['cols'][s['col']]; x0,x1=min(x0,x1),max(x0,x1)
    d.rectangle([x0+6,s['y0']+3,x1-6,s['y1']-3],outline=(255,0,0),width=3)
xs=[min(c) for c in g['cols']]+[max(c) for c in g['cols']]
im=im.crop((min(xs)-10,g['t']-10,max(xs)+10,g['b']+10))
w=int(sys.argv[3]) if len(sys.argv)>3 else 520
im.resize((w,int(im.size[1]*w/im.size[0]))).save(f'/tmp/claude-0/v{k}.jpg',quality=80)
