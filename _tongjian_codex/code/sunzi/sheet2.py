import json,sys,random
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf',16)
A=json.load(open('/mnt/project-files/一孔学-内-自媒体/数据/网站素材/_孙子/原页逐字框.json'))['句']
B=json.load(open('/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/fixed.json'))['句']
ids=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else random.Random(int(sys.argv[1])).sample(sorted(A),12)
tiles=[]
for sid in ids:
    for lab,S in (('前',A),('后',B)):
        bs=S[sid]; k=bs[-1][0]; xs=[b for b in bs if b[0]==k]
        im=Image.open(f'/home/user/yikonglu-img/sunzi/yb/{k}.webp').convert('RGB'); d=ImageDraw.Draw(im)
        for b in xs: d.rectangle([b[1],b[2],b[1]+b[3],b[2]+b[4]],outline=(230,0,0),width=3)
        x0=min(b[1] for b in xs)-50; x1=max(b[1]+b[3] for b in xs)+50; y0=max(0,min(b[2] for b in xs)-60); y1=min(im.height,max(b[2]+b[4] for b in xs)+60)
        t=im.crop((max(0,x0),y0,min(im.width,x1),y1)); t.thumbnail((150,620))
        c=Image.new('RGB',(156,650),'white'); c.paste(t,(3,24)); ImageDraw.Draw(c).text((3,3),sid+lab,fill=(0,0,0),font=F); tiles.append(c)
o=Image.new('RGB',(156*len(tiles),650),'white')
for i,t in enumerate(tiles): o.paste(t,(156*i,0))
o.save(sys.argv[3] if len(sys.argv)>3 else '/mnt/project-files/.传输/通鉴五任/sunzi_zhuzi/cmp.png')
