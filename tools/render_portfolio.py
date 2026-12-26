"""Render GitHub-compatible graphics using the actual public artwork and fonts
from Aditya's portfolio source. Usage: python tools/render_portfolio.py SOURCE
SOURCE is the portfolio's src/ directory (assets/ and fonts/).
The portfolio glyphs SVG may be supplied as SOURCE/glyphs.svg.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import math, sys, numpy as np
from scipy.ndimage import label, binary_dilation, find_objects

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/portfolio';OUT.mkdir(exist_ok=True)
SRC=Path(sys.argv[1]);ART=SRC/'assets';FONTS=SRC/'fonts'
BG='#10110F';DEEP='#0A0B09';FG='#F2F0E8';TILE='#1A1B18';TILE2='#232420';MUTED='#A3A59D';LINE='#2E2F2B';LIME='#C7FF3E'
def font(n,face='display'):
    f=ImageFont.truetype(str(FONTS/({'display':'GeneralSans-600.woff2','regular':'GeneralSans-500.woff2','body':'Quicksand.woff2','mono':'IBMPlexMono.woff2'}[face])),n)
    if face=='body':f.set_variation_by_name('Medium')
    return f
def txt(d,xy,s,n=22,c=FG,face='display',anchor=None):
    d.text(xy,s,font=font(n,face),fill=c,anchor=anchor)
def sz(s,n=22,face='display'):return font(n,face).getlength(s)
def openart(kind,name):return Image.open(ART/kind/(name+'.webp')).convert('RGBA')
def base(w,h,color=BG):return Image.new('RGB',(w,h),color)
def put(im,art,box,angle=0):
    x,y,w,h=box; a=art.copy();a.thumbnail((int(w),int(h)),Image.Resampling.LANCZOS)
    if angle:a=a.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    im.paste(a,(round(x+(w-a.width)/2),round(y+(h-a.height)/2)),a)
def glyph(d,name,x,y,r,c=LIME,angle=0):
    if name=='hole':
        d.rectangle((x-r,y-r,x+r,y+r),fill=c);d.ellipse((x-r*.68,y-r*.68,x+r*.68,y+r*.68),fill=BG)
    elif name=='burst':
        pts=[]
        for i in range(28):
            a=angle+2*math.pi*i/28-math.pi/2;rr=r if i%2==0 else r*.68
            pts.append((x+rr*math.cos(a),y+rr*math.sin(a)))
        d.polygon(pts,fill=c)
    elif name=='clover':
        for xx in [-.44,.44]:
            for yy in [-.44,.44]:
                q=r*.58;cx=x+xx*r;cy=y+yy*r;d.ellipse((cx-q,cy-q,cx+q,cy+q),fill=c)
        d.rectangle((x-r*.41,y-r*.41,x+r*.41,y+r*.41),fill=c)
    elif name=='plus':
        d.polygon([(x-r*.33,y-r),(x+r*.33,y-r),(x+r*.23,y-r*.23),(x+r,y-r*.33),(x+r,y+r*.33),(x+r*.23,y+r*.23),(x+r*.33,y+r),(x-r*.33,y+r),(x-r*.23,y+r*.23),(x-r,y+r*.33),(x-r,y-r*.33),(x-r*.23,y-r*.23)],fill=c)
    else:
        pts=[(x,y-r),(x+r*.19,y-r*.19),(x+r,y),(x+r*.19,y+r*.19),(x,y+r),(x-r*.19,y+r*.19),(x-r,y),(x-r*.19,y-r*.19)]
        d.polygon(pts,fill=c)
def round_mask(size,r):
    m=Image.new('L',size);ImageDraw.Draw(m).rounded_rectangle((0,0,size[0]-1,size[1]-1),radius=r,fill=255);return m
def panel_pic(im,art,xy,size,r=18):
    a=ImageOps.fit(art.convert('RGB'),size,Image.Resampling.LANCZOS);im.paste(a,xy,round_mask(size,r))
def halo(im,x,y,rx,ry):
    a=Image.new('RGBA',im.size);d=ImageDraw.Draw(a);d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(199,255,62,28));a=a.filter(ImageFilter.GaussianBlur(90));im.paste(a,(0,0),a)
hero_art=openart('characters','hero');wave_art=openart('characters','wave');avatar=openart('characters','avatar')
skills=[('AI ENGINEERING','agents','LLMs / RAG / MCP'),('FULL-STACK WEB','fullstack','React / FastAPI / Node.js'),('DEVOPS & CLOUD','devops','AWS / Docker / CI/CD')]
# Isolate the separate, floating companion from the portfolio hero, retaining
# antialiased boundaries. This is the exact existing portfolio asset.
rgba=np.array(hero_art);labels,n=label(rgba[:,:,3]>25);components=find_objects(labels)
candidates=[]
for i,sl in enumerate(components,1):
    if sl and (sl[0].stop-sl[0].start)>150 and (sl[1].stop-sl[1].start)>150:
        area=int((labels==i).sum());candidates.append((i,area,sl))
# Robot is the third large disconnected component: distinct from character and laptop.
robot_label=next(i for i,a,sl in candidates if 290<sl[1].start<320 and 310<sl[0].start<340)
mask=binary_dilation(labels==robot_label,iterations=3);rgba[:,:,3]=np.where(mask,rgba[:,:,3],0)
companion=Image.fromarray(rgba).crop(Image.fromarray(rgba).getbbox())
def hero(i,n):
    w,h=1200,474;im=base(w,h);halo(im,928,237,250,205)
    p=2*math.pi*i/n
    put(im,hero_art,(610,11+5*math.sin(p),575,449),1.3*math.sin(p))
    d=ImageDraw.Draw(im);d.line((26,0,26,h),fill=LINE);d.line((1174,0,1174,h),fill=LINE)
    # Exact portfolio name lockup and available role.
    a=avatar.resize((44,44),Image.Resampling.LANCZOS);m=Image.new('L',(44,44));ImageDraw.Draw(m).ellipse((0,0,43,43),fill=255);im.paste(a,(44,28),m)
    txt(d,(99,28),'aditya',29,FG);x=99+sz('aditya',29);txt(d,(x,28),'.',29,LIME);txt(d,(x+sz('.',29),28),'karmalkar',29,MUTED,'regular')
    txt(d,(46,90),'SOFTWARE  /  DEVOPS  /  AI ENGINEER',19,MUTED,'mono')
    # Portfolio's actual rotating headline and glyph language, adapted to a README.
    words=['RELEASE','AI AGENT','REST API','PIPELINE']
    word=words[min(len(words)-1,int(i*len(words)/n))]
    for x,y,s,g in [(44,122,'FROM IDEA','hole'),(100,205,'TO LIVE','burst'),(44,288,word,'clover')]:
        txt(d,(x,y),s,83,FG);end=x+sz(s,83)
        if y==288:txt(d,(end,y),'.',83,LIME);end+=sz('.',83)
        glyph(d,g,end+41,y+52,26,LIME,angle=p*.5)
    txt(d,(46,404),'Building AI agents, REST APIs, full-stack products',20,FG,'body')
    txt(d,(46,431),'and cloud pipelines that go all the way to production.',20,FG,'body')
    return im
def capabilities(i,n):
    w,h=1200,265;im=base(w,h,DEEP);p=2*math.pi*i/n
    for j,(title,asset,sub) in enumerate(skills):
        x=7+j*399;d=ImageDraw.Draw(im)
        d.rounded_rectangle((x,7,x+386,257),23,fill=FG if j==0 else TILE,outline=LINE,width=1)
        # Condensed card composition inspired by the actual white selected portfolio tile.
        c=BG if j==0 else FG
        art=openart('skills',asset);put(im,art,(x+172,42+4*math.sin(p+j),204,206),math.sin(p+j)*.9)
        d=ImageDraw.Draw(im);glyph(d,['clover','plus','burst'][j],x+41,43,17,BG if j==0 else LIME)
        words={'AI ENGINEERING':['AI','ENGINEERING'],'FULL-STACK WEB':['FULL-STACK','WEB'],'DEVOPS & CLOUD':['DEVOPS','& CLOUD']}[title]
        for k,s in enumerate(words):txt(d,(x+18,92+k*28),s,25,c)
        # Tool lines intentionally wrap, to maintain the 3D art silhouette.
        tool={'agents':['LLMs / RAG','MCP'], 'fullstack':['React / FastAPI','Node.js'], 'devops':['AWS / Docker','CI/CD']}[asset]
        for k,s in enumerate(tool):txt(d,(x+18,185+k*20),s,15,'#4B4D43' if j==0 else MUTED,'mono')
    return im
def selected():
    w,h=1200,338;im=base(w,h,DEEP)
    projects=[('crashedqa','CRASHEDQA','Hackathon winner'),('becomes','BECOMES','AI web design generator'),('codenest','CODENEST IDE','Cloud IDE · 50+ weekly users')]
    for j,(asset,title,sub) in enumerate(projects):
        x=6+j*399;panel_pic(im,openart('projects',asset),(x,6),(386,267),20)
        d=ImageDraw.Draw(im);d.rounded_rectangle((x,273,x+386,331),12,fill=TILE)
        txt(d,(x+15,278),title,24,FG)
        txt(d,(x+16,306),sub,17,MUTED,'body')
        glyph(d,'spark',x+361,300,12,LIME)
    return im
def stats():
    im=base(1200,158,LIME);d=ImageDraw.Draw(im)
    for i,(n,k) in enumerate([('50+','WEEKLY USERS'),('40%','FASTER DEPLOYS'),('200+','STUDENTS TAUGHT')]):
        x=37+i*399;txt(d,(x,8),n,82,BG);txt(d,(x+3,107),k,22,BG,'mono')
        if i<2:d.line((x+365,21,x+365,138),fill='#99C832',width=2)
    return im
def quest(i,n):
    w,h=1200,290;im=base(w,h);d=ImageDraw.Draw(im)
    txt(d,(35,22),'DEVELOPER QUEST',19,LIME,'mono')
    txt(d,(32,65),'PLAY YOUR',58,FG);txt(d,(32,122),'WAY THROUGH.',58,FG)
    txt(d,(37,218),'Three sectors. Three cores each.',20,MUTED,'body')
    glyph(d,'burst',511,97,27,LIME,2*math.pi*i/n)
    oX,oY=929,76;tw,th=82,33
    for z in range(11):
        for y in range(5):
            x=z-y
            if 0<=x<6:
                X=oX+(x-y)*tw/2;Y=oY+(x+y)*th/2
                a,b,c,e=(X,Y-th/2),(X+tw/2,Y),(X,Y+th/2),(X-tw/2,Y)
                d.polygon([e,c,(c[0],c[1]+8),(e[0],e[1]+8)],fill='#131610',outline='#46513A')
                d.polygon([c,b,(b[0],b[1]+8),(c[0],c[1]+8)],fill='#10130E',outline='#46513A')
                d.polygon([a,b,c,e],fill='#292E22' if (x+y)%2 else '#333B28',outline='#515E40')
    for x,y in [(0,2),(2,1),(4,2)]:
        X=oX+(x-y)*tw/2;Y=oY+(x+y)*th/2
        d.polygon([(X,Y-29),(X+10,Y-14),(X,Y+1),(X-10,Y-14)],fill=LIME,outline=FG)
    X,Y=oX+(5-4)*tw/2,oY+(5+4)*th/2
    d.ellipse((X-22,Y-43,X+22,Y+5),outline=LIME,width=3)
    p=.5-.5*math.cos(2*math.pi*i/n);x=oX+(5*p-3)*tw/2;y=oY+(5*p+3)*th/2
    put(im,companion,(x-60,y-104+5*math.sin(2*math.pi*i/n),120,100),3*math.sin(2*math.pi*i/n))
    return im
def contact(i,n):
    im=base(1200,239,LIME);p=2*math.pi*i/n;d=ImageDraw.Draw(im)
    txt(d,(36,29),'LET’S TALK.',87,BG);glyph(d,'spark',576,91,28,BG,p)
    txt(d,(40,139),'Have an idea that should be live by now?',25,BG,'body')
    txt(d,(40,177),'adityanv.karmalkar@gmail.com',22,BG,'regular')
    put(im,wave_art,(818,14+3*math.sin(p),310,270),1.2*math.sin(p))
    return im
def export(name,fn,n=24,duration=140):
    frames=[fn(i,n) for i in range(n)];w,h=frames[0].size
    still=frames[0]
    if name=='hero':
        frames=[f.resize((1040,411),Image.Resampling.LANCZOS) for f in frames];w,h=frames[0].size
    sample=Image.new('RGB',(w,h*4))
    for j,k in enumerate([0,n//4,n//2,3*n//4]): sample.paste(frames[k],(0,j*h))
    pal=sample.quantize(256,method=Image.Quantize.MEDIANCUT)
    indexed=[a.quantize(palette=pal,dither=Image.Dither.NONE) for a in frames]
    indexed[0].save(OUT/(name+'.gif'),save_all=True,append_images=indexed[1:],duration=duration,loop=0,optimize=True,disposal=1)
    still.save(OUT/(name+'.png'),optimize=True)
def sprite_sheet():
    tile=196;sheet=Image.new('RGBA',(tile*4,tile*2));portrait=Image.new('RGBA',(240,240))
    for i in range(8):
        a=companion.copy();a.thumbnail((144,148),Image.Resampling.LANCZOS);a=a.rotate(4*math.sin(i*math.pi/4),Image.Resampling.BICUBIC,expand=True)
        sheet.alpha_composite(a,(tile*(i%4)+(tile-a.width)//2,tile*(i//4)+tile-a.height-26+int(4*math.sin(i*math.pi/4))))
    a=companion.copy();a.thumbnail((200,200),Image.Resampling.LANCZOS);portrait.alpha_composite(a,((240-a.width)//2,(240-a.height)//2))
    sheet.save(ROOT/'docs/assets/patch-sprites.png',optimize=True);portrait.save(ROOT/'docs/assets/patch-portrait.png',optimize=True)
if __name__=='__main__':
    for name,fn,n in [('hero',hero,20),('skills',capabilities,16),('quest',quest,20),('contact',contact,20)]:export(name,fn,n)
    selected().save(OUT/'projects.webp',quality=92);stats().save(OUT/'impact.png',optimize=True)
    sprite_sheet()
