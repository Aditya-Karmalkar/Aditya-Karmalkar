"""Original editorial portfolio artwork, using the Blender-rendered Patch frames.
Usage: python tools/render_studio.py /tmp/ak_robot_frames
"""
from pathlib import Path
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/studio'
OUT.mkdir(parents=True,exist_ok=True)
F=Path('/usr/share/fonts/truetype/artifacts')
PAPER='#F2EFE6'; INK='#202C27'; FOREST='#25382F'; SOFT='#66776B'; RUST='#B54F34'; LINE='#CFCDC0'; SAND='#E4DFD1'; WHITE='#FFFDF5'; MOSS='#A6B298'
def font(size,face='sans'):
    paths={'sans':'inter/Inter_400Regular.ttf','bold':'inter/Inter_600SemiBold.ttf','serif':'playfair-display/PlayfairDisplay_400Regular.ttf','italic':'playfair-display/PlayfairDisplay_400Regular_Italic.ttf','mono':'dm-mono/DMMono_400Regular.ttf'}
    try: return ImageFont.truetype(str(F/paths[face]),size)
    except OSError: return ImageFont.truetype('DejaVuSans.ttf' if face!='serif' else 'DejaVuSerif.ttf',size)
def label(d,xy,s,size=20,color=INK,face='sans',anchor=None):d.text(xy,s,font=font(size,face),fill=color,anchor=anchor)
def lerp(a,b,t):
    a=np.array(tuple(bytes.fromhex(a[1:])));b=np.array(tuple(bytes.fromhex(b[1:])))
    return tuple(np.round(a+(b-a)*t).astype(int))
def base(w,h,color=PAPER):return Image.new('RGB',(w,h),color)
def line(d,xy,c=LINE,w=1):d.line(xy,fill=c,width=w)
def dot(d,x,y,r,c,outline=None):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=outline)
def shadow(im,x,y,rx,ry,opacity=95):
    layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer);d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(25,30,23,opacity))
    layer=layer.filter(ImageFilter.GaussianBlur(max(4,ry//2)))
    im.paste(layer,(0,0),layer)
def warm(im):
    a=np.array(im.convert('RGBA')).astype(float); rgb=a[:,:,:3];r,g,b=np.moveaxis(rgb,-1,0)
    lum=(r*.2126+g*.7152+b*.0722)/255
    # Retain the original modeled material highlights and shadows, not a flat recolor.
    stops=np.array([0,.14,.4,.72,1]); colors=np.array([[13,23,21],[30,43,35],[109,117,101],[188,181,159],[255,247,226]])
    for c in range(3):a[:,:,c]=np.interp(lum,stops,colors[:,c])
    # Green/mint emitters become warm amber; violet metal becomes muted brass.
    mint=(g>r*1.15)&(g>b*.95)&(g>125)&(r<185)
    purple=(b>r*1.13)&(b>g*1.18)&(b>100)&(r>60)
    for c,v in enumerate([228,173,93]):a[:,:,c]=np.where(mint,.65*v+.35*a[:,:,c],a[:,:,c])
    for c,v in enumerate([150,127,80]):a[:,:,c]=np.where(purple,.55*v+.45*a[:,:,c],a[:,:,c])
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
frames=[warm(Image.open(p)) for p in sorted(Path(sys.argv[1]).glob('patch-*.png'))]
assert len(frames)>=8
bounds=[f.getbbox() for f in frames]
crop=(min(b[0] for b in bounds),min(b[1] for b in bounds),max(b[2] for b in bounds),max(b[3] for b in bounds))
sprites=[f.crop(crop) for f in frames]
def robot(im,i,x,y,height,flip=False,shadow_on=True):
    s=sprites[i%len(sprites)];s=s.resize((round(height*s.width/s.height),height),Image.Resampling.LANCZOS)
    if flip:s=s.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if shadow_on:shadow(im,x,y-1,s.width*.40,11,65)
    im.paste(s,(round(x-s.width/2),round(y-height)),s)
def hero(i,n):
    im=base(1200,448);d=ImageDraw.Draw(im)
    d.rectangle((750,0,1199,447),fill=SAND)
    # Architectural framing: one clean rule and a quiet miniature exhibition stage.
    line(d,(43,65,710,65),INK,1);line(d,(43,371,710,371),LINE)
    label(d,(43,27),'SOFTWARE ENGINEER',20,SOFT,'mono')
    label(d,(710,27),'PUNE, INDIA',20,SOFT,'mono','ra')
    label(d,(40,76),'Aditya',107,INK,'serif')
    label(d,(40,183),'Karmalkar',107,INK,'serif')
    label(d,(47,321),'Full-stack  /  Applied AI  /  Cloud',24,INK,'sans')
    label(d,(47,391),'Building useful software, end to end.',23,SOFT,'sans')
    # Matte paper-toned plinth and orbital line, with a true 3D animated character.
    d.ellipse((807,34,1140,367),outline='#C1BEB0',width=2)
    d.arc((839,66,1108,335),190,335,fill='#C1BEB0',width=1)
    line(d,(777,204,1168,204),'#C9C5B8')
    line(d,(973,17,973,381),'#C9C5B8')
    d.rectangle((792,222,1152,376),fill=SAND)
    shadow(im,975,354,134,24,80);d=ImageDraw.Draw(im)
    d.ellipse((831,298,1115,385),fill='#B4B2A1')
    d.rectangle((831,319,1115,341),fill='#B4B2A1')
    d.ellipse((831,286,1115,359),fill='#DBD7C7',outline='#ADAE9B',width=2)
    d.ellipse((866,296,1080,350),outline='#C1BEAB',width=1)
    phase=2*math.pi*i/n
    robot(im,i,974+16*math.sin(phase),325+2*math.cos(phase*2),278,False)
    d=ImageDraw.Draw(im)
    dot(d,779,25,5,RUST);label(d,(793,17),'PATCH',17,SOFT,'mono')
    label(d,(1167,408),'ORIGINAL 3D CHARACTER',14,SOFT,'mono','ra')
    return im
def work(i,n):
    im=base(1200,257,FOREST);d=ImageDraw.Draw(im)
    label(d,(39,26),'MITHUB',20,MOSS,'mono')
    label(d,(38,69),'A better way',42,WHITE,'serif')
    label(d,(38,120),'to work together.',42,WHITE,'serif')
    label(d,(41,194),'Branches, reviews and creative files.',19,'#D3D9CB')
    line(d,(492,26,492,231),'#556B5C')
    # A diagram, not a fictitious product screenshot. A commit branches to a revision,
    # receives review, and merges. Animated robot walks along the release track.
    y=145; x1,x2,x3,x4=544,686,846,1098
    line(d,(x1,y,x4,y),'#8DA18B',2)
    line(d,(x2,y,x2+48,75,x3,75,x3+47,y),'#C8C7AD',2)
    for x,y2 in [(x1,y),(x2,y),(x2+48,75),(x3,75),(x3+47,y),(x4,y)]:
        dot(d,x,y2,7,FOREST,'#D1D5C4')
    label(d,(x1,110),'main',17,'#D3D9CB','mono','ma')
    label(d,(x2+48,48),'revision',17,'#D3D9CB','mono','ma')
    label(d,(x3,48),'review',17,'#D3D9CB','mono','ma')
    label(d,(x4,110),'merge',17,'#D3D9CB','mono','ma')
    progress=.5-.5*math.cos(2*math.pi*i/n)
    x=555+528*progress
    dot(d,x,145,8,'#D98A5D')
    robot(im,i,x,243,83,i>n/2)
    return im
def skill(i,n):
    im=base(1200,150,SAND);d=ImageDraw.Draw(im)
    # A single small animated running diagram rather than a second wall-sized card.
    stages=[(128,'BUILD'),(433,'TEST'),(739,'DEPLOY'),(1044,'OBSERVE')]
    line(d,(128,84,1044,84),'#B5BCAB',3)
    for x,title in stages:
        dot(d,x,84,7,FOREST)
        label(d,(x,105),title,18,INK,'mono','ma')
    p=.5-.5*math.cos(2*math.pi*i/n)
    x=128+916*p
    dot(d,x,84,9,RUST)
    robot(im,i,x,79,73,i>n/2)
    return im
def quest(i,n):
    im=base(1200,310,PAPER);d=ImageDraw.Draw(im)
    d.rectangle((0,0,510,309),fill=FOREST)
    label(d,(42,33),'DEVELOPER QUEST',19,MOSS,'mono')
    label(d,(40,88),'Three sectors.',44,WHITE,'serif')
    label(d,(40,142),'One little robot.',42,WHITE,'serif')
    line(d,(42,219,467,219),'#667B6D')
    label(d,(43,239),'A custom playable portfolio game.',19,'#D3D9CB')
    # Isometric board: miniature version of the original game's map.
    ox,oy=833,67;tw,th=97,42
    for z in range(10):
        for y in range(4):
            x=z-y
            if 0<=x<6:
                X=ox+(x-y)*tw/2;Y=oy+(x+y)*th/2
                a,b,c,e=[(X,Y-th/2),(X+tw/2,Y),(X,Y+th/2),(X-tw/2,Y)]
                d.polygon([e,c,(c[0],c[1]+9),(e[0],e[1]+9)],fill='#ABAFA0',outline='#8D9986')
                d.polygon([c,b,(b[0],b[1]+9),(c[0],c[1]+9)],fill='#929D89',outline='#75816E')
                d.polygon([a,b,c,e],fill='#D7D9C8' if(x+y)%2 else '#C8CDBA',outline='#9DA790')
    for x,y in [(0,1),(2,1),(4,2)]:
        X=ox+(x-y)*tw/2;Y=oy+(x+y)*th/2
        d.polygon([(X,Y-35),(X+11,Y-18),(X,Y-2),(X-11,Y-18)],fill=RUST,outline='#EAC5AB')
    X,Y=ox+(5-3)*tw/2,oy+(5+3)*th/2
    d.ellipse((X-23,Y-44,X+23,Y+7),outline=FOREST,width=3)
    phase=2*math.pi*i/n;p=.5-.5*math.cos(phase);x=ox+(5*p-2)*tw/2;y=oy+(5*p+2)*th/2
    robot(im,i,x,y,125,i>n/2)
    return im
def export(name,render,n=32,duration=110):
    images=[render(i,n) for i in range(n)]
    first=images[0];sample=Image.new('RGB',(first.width,first.height*4))
    for j,k in enumerate([0,n//4,n//2,3*n//4]):sample.paste(images[k],(0,j*first.height))
    palette=sample.quantize(256,method=Image.Quantize.MEDIANCUT)
    indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
    indexed[0].save(OUT/(name+'.gif'),save_all=True,append_images=indexed[1:],duration=duration,loop=0,optimize=True,disposal=1)
    first.save(OUT/(name+'.png'),optimize=True)
# Preserve the original game sprite-sheet dimensions and animation.
def game_sprites():
    tile=196;sheet=Image.new('RGBA',(tile*4,tile*2))
    for i in range(8):
        spr=sprites[round(i*len(sprites)/8)].copy();spr.thumbnail((tile-8,tile-8),Image.Resampling.LANCZOS)
        sheet.alpha_composite(spr,(i%4*tile+(tile-spr.width)//2,i//4*tile+tile-spr.height-5))
    sheet.save(ROOT/'docs/assets/patch-sprites.png',optimize=True)
    portrait=Image.new('RGBA',(240,240));spr=sprites[0].copy();spr.thumbnail((220,220),Image.Resampling.LANCZOS)
    portrait.alpha_composite(spr,((240-spr.width)//2,(240-spr.height)//2))
    portrait.save(ROOT/'docs/assets/patch-portrait.png',optimize=True)
if __name__=='__main__':
    for name,fn in [('identity',hero),('mithub',work),('engineering',skill),('quest',quest)]:export(name,fn)
    game_sprites()
