from PIL import Image, ImageDraw, ImageFont
import math, os
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def icon(path, c1, c2, letter, size=1024):
    im=Image.new("RGB",(size,size)); d=ImageDraw.Draw(im)
    for y in range(size):
        t=y/size; d.line([(0,y),(size,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    # soft circle glow
    g=Image.new("L",(size,size),0); gd=ImageDraw.Draw(g); gd.ellipse([size*.55,-size*.2,size*1.2,size*.45],fill=40)
    im.paste((255,255,255),(0,0),g)
    f=ImageFont.truetype(F,int(size*.56)); 
    b=d.textbbox((0,0),letter,font=f); w,h=b[2]-b[0],b[3]-b[1]
    d.text(((size-w)/2-b[0],(size-h)/2-b[1]-size*.03),letter,font=f,fill="white")
    # small ball bottom-right
    r=size*.11; cx,cy=size*.72,size*.72
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill="white",outline=c2,width=int(size*.012))
    pts=[(cx+r*.45*math.cos(math.radians(a)),cy+r*.45*math.sin(math.radians(a))) for a in range(-90,270,72)]
    d.polygon(pts,fill=c2)
    im.save(path)
    for s in (512,192,180): im.resize((s,s),Image.LANCZOS).save(path.replace("1024",str(s)))
for kid,c1,c2,L in [("rasheed",(23,190,170),(10,95,87),"R"),("soleiman",(130,115,255),(58,47,158),"S")]:
    os.makedirs(f"/home/user/site/{kid}",exist_ok=True)
    icon(f"/home/user/site/{kid}/icon-1024.png",c1,c2,L)
