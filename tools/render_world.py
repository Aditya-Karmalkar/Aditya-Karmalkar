"""Compose original Blender mascot renders into animated GitHub-safe artwork.
Run after render_mascot.py: python tools/render_world.py /tmp/ak_robot_frames
"""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"assets/world";WEB=ROOT/"docs/assets"
OUT.mkdir(parents=True,exist_ok=True);WEB.mkdir(parents=True,exist_ok=True)
FRAMES=Path(sys.argv[1]) if len(sys.argv)>1 else Path("/tmp/ak_robot_frames")
sprites=[Image.open(p).convert("RGBA") for p in sorted(FRAMES.glob("patch-*.png"))]
assert len(sprites)>=8, "Run Blender renderer first."
# A consistent crop preserves the movement across frames.
box=None
for im in sprites:
 b=im.getbbox()
 box=b if box is None else (min(box[0],b[0]),min(box[1],b[1]),max(box[2],b[2]),max(box[3],b[3]))
sprites=[im.crop(box) for im in sprites]
F=Path("/usr/share/fonts/truetype/artifacts")
MINT="#7DFAD1";VIOLET="#A29BFE";INK="#F0F5FC";MUTED="#B0BFD6";BGC="#0A101F";CYAN="#71DBFF";CORAL="#FF91B3"

def font(size,bold=False,grotesk=False):
 p=F/("space-grotesk" if grotesk else "inter")/((("SpaceGrotesk" if grotesk else "Inter")+("_700Bold.ttf" if bold else "_400Regular.ttf")))
 try:return ImageFont.truetype(str(p),size)
 except OSError:return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",size)
def text(d,xy,s,size=20,color=INK,bold=False,anchor=None,grotesk=False):d.text(xy,s,font=font(size,bold,grotesk),fill=color,anchor=anchor)
def blend(a,b,t):
 a=tuple(bytes.fromhex(a[1:]));b=tuple(bytes.fromhex(b[1:]));return tuple(round(x+(y-x)*max(0,min(1,t))) for x,y in zip(a,b))
def bg(w,h,accent="#24445C"):
 im=Image.new("RGB",(w,h),BGC);d=ImageDraw.Draw(im)
 # Restrained hand-built radial light, aligned to the activity scene.
 for r in range(460,1,-10):
  d.ellipse((int(w*.8-r),int(h*.55-r*.6),int(w*.8+r),int(h*.55+r*.6)),fill=blend(BGC,accent,.42*(1-r/460)**.85))
 for y in range(0,h,30):d.line((0,y,w,y),fill="#18253A",width=1)
 for x in range(0,w,38):d.line((x,0,x,h),fill="#18253A",width=1)
 # Selective depth markers, not decorative copy.
 rng=random.Random(67)
 for i in range(44):
  x=rng.randrange(10,w-10);y=rng.randrange(8,h-8)
  d.ellipse((x,y,x+2,y+2),fill="#31465C")
 d.rounded_rectangle((1,1,w-2,h-2),radius=25,outline="#31445C",width=2)
 return im
def glow(im, center, radius,color):
 layer=Image.new("RGBA",im.size,(0,0,0,0));dd=ImageDraw.Draw(layer);x,y=center
 dd.ellipse((x-radius,y-radius*.45,x+radius,y+radius*.45),fill=(*bytes.fromhex(color[1:]),88))
 layer=layer.filter(ImageFilter.GaussianBlur(max(9,radius//5)));im.alpha_composite(layer) if im.mode=="RGBA" else im.paste(layer,(0,0),layer)
def platform(d,x,y,size,accent,wide=False):
 w=size;h=size*.36;depth=18 if wide else 13
 points=[(x,y-h),(x+w,y),(x,y+h),(x-w,y)]
 d.polygon([(x-w,y),(x,y+h),(x,y+h+depth),(x-w,y+depth)],fill="#172940",outline="#355470")
 d.polygon([(x,y+h),(x+w,y),(x+w,y+depth),(x,y+h+depth)],fill="#0F2036",outline="#2F4765")
 d.polygon(points,fill="#1A334A",outline=accent,width=2)
 d.line((x-w*.72,y,x,y+h*.72,x+w*.72,y),fill="#355875",width=1)
def place(im, index,x,y,height,flip=False):
 spr=sprites[index%len(sprites)];ratio=height/spr.height;size=(round(spr.width*ratio),height)
 im2=spr.resize(size,Image.Resampling.LANCZOS)
 if flip:im2=im2.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 # Foot-contact shadow and soft local cyan emission.
 d=ImageDraw.Draw(im);d.ellipse((x-size[0]*.48,y-10,x+size[0]*.48,y+8),fill="#060F20",outline="#25485B",width=1)
 im.paste(im2,(round(x-size[0]/2),round(y-height)),im2)

def chip(d,x,y,w,title,sub,accent):
 d.rounded_rectangle((x,y,x+w,y+66),radius=10,fill="#12243A",outline="#42627A",width=2)
 d.rectangle((x+10,y+11,x+14,y+54),fill=accent)
 text(d,(x+24,y+10),title,19,INK,True)
 text(d,(x+24,y+36),sub,14,MUTED)
def icon(d,kind,x,y,c):
 if kind=="branch":
  d.line((x-35,y-10,x-9,y-10,x+15,y-31,x+40,y-31),fill=c,width=4)
  d.line((x-9,y-10,x+15,y+13,x+40,y+13),fill=c,width=4)
  for a,b in [(-35,-10),(-9,-10),(40,-31),(40,13)]: d.ellipse((x+a-6,y+b-6,x+a+6,y+b+6),fill=c)
 elif kind=="ui":
  for off in [-18,0,18]:
   d.rounded_rectangle((x-42+off,y-24+off//3,x+13+off,y+21+off//3),radius=5,fill="#20364D",outline=c,width=2)
   d.line((x-34+off,y-13+off//3,x+4+off,y-13+off//3),fill=c,width=2)
 elif kind=="cloud":
  d.rounded_rectangle((x-45,y-18,x+45,y+18),radius=15,fill="#233D56",outline=c,width=3)
  for xx in [-20,0,20]:d.ellipse((x+xx-3,y-3,x+xx+3,y+3),fill=c)
 else:
  d.rounded_rectangle((x-39,y-25,x+39,y+25),radius=7,fill="#192D44",outline=c,width=2)
  d.line((x-24,y-8,x-8,y+8,x-24,y+14),fill=c,width=3)
  d.line((x+24,y-8,x+8,y+8,x+24,y+14),fill=c,width=3)
def module(d,x,y,title,sub,c,kind):
 platform(d,x,y+11,108,c)
 d.polygon([(x-76,y-70),(x+76,y-70),(x+76,y+1),(x-76,y+1)],fill="#183047",outline="#436179",width=2)
 d.rounded_rectangle((x-70,y-65,x+70,y-1),radius=8,fill="#13243A",outline=c,width=2)
 icon(d,kind,x,y-34,c)
 text(d,(x,y+61),title,21,INK,True,anchor="mm",grotesk=True)
 text(d,(x,y+83),sub,14,MUTED,anchor="mm")

def hero(i,n):
 w,h=1200,400;im=bg(w,h,"#324974");d=ImageDraw.Draw(im)
 # dark editorial text zone, contrasted with scene on the right
 d.rounded_rectangle((22,22,622,377),radius=21,fill="#0A1425",outline="#263E55",width=2)
 d.rounded_rectangle((48,47,100,99),radius=13,fill="#19334B",outline=MINT,width=2)
 text(d,(74,73),"AK",24,INK,True,"mm",True)
 text(d,(115,48),"ADITYA KARMALKAR",18,MINT,True)
 text(d,(115,74),"SOFTWARE ENGINEER  /  PUNE, INDIA",14,MUTED)
 text(d,(47,125),"Welcome to",57,INK,True,grotesk=True)
 text(d,(47,186),"my developer",57,INK,True,grotesk=True)
 text(d,(47,247),"world.",70,MINT,True,grotesk=True)
 text(d,(49,334),"Full-stack  /  Applied AI  /  Cloud engineering",18,MUTED)
 # A cinematic station with floating project windows and an isometric runway.
 platform(d,927,301,215,MINT,True);platform(d,928,268,132,VIOLET)
 for xx,yy in [(717,86),(1118,111),(741,216)]:d.line((xx,yy,927,259),fill="#3C5D76",width=2)
 chip(d,658,47,197,"Product lab","Interfaces & tools",MINT)
 chip(d,1000,39,178,"Cloud hub","Systems & delivery",VIOLET)
 chip(d,640,191,151,"AI lab","Agent workflows",CYAN)
 # ring underneath the moving mascot
 cx=930+19*math.sin(2*math.pi*i/n)
 d.ellipse((cx-99,292,cx+99,333),outline="#7DFAD1",width=2)
 glow(im,(cx,303),105,MINT)
 place(im,i,cx,316+3*math.sin(2*math.pi*i/n),228)
 text(d,(1152,366),"PATCH / YOUR GUIDE",15,MINT,True,anchor="ra")
 return im

def section(i,n,kind):
 w,h=1200,400
 specs={
 "projects":("PRODUCT WORLD","Build tools that solve real problems.",[("Mithub","Media collaboration","branch",MINT),("Becomes","Adaptive web","ui",VIOLET),("CodeNest","Cloud development","terminal",CYAN)]),
 "skills":("ENGINEERING LAB","From interfaces to reliable infrastructure.",[("Full-stack","APIs + interfaces","terminal",CYAN),("Applied AI","Agents + RAG","branch",VIOLET),("Cloud","Deploy + observe","cloud",MINT)]),
 "impact":("FIELD NOTES","Measured results from internship and project work.",[("40% faster","CI/CD deployments","cloud",MINT),("~25% better","API responsiveness","terminal",VIOLET),("50+ weekly","CodeNest users","ui",CYAN)]),
 "quest":("DEVELOPER QUEST","Collect data cores. Avoid sentries. Unlock projects.",[("Lab","Collect","terminal",MINT),("Intelligence","Navigate","branch",VIOLET),("Frontier","Deploy","cloud",CYAN)])
 }
 title,subtitle,mods=specs[kind];mood={"projects":"#285A63","skills":"#514080","impact":"#32635D","quest":"#353B85"}[kind];im=bg(w,h,mood);d=ImageDraw.Draw(im)
 text(d,(39,26),title,30,INK,True,grotesk=True)
 text(d,(39,65),subtitle,18,MUTED)
 # Each location has a different visual language, not one repeated template.
 if kind=="quest":
  d.rounded_rectangle((25,94,415,365),radius=16,fill="#0C1729",outline="#3F5775",width=2)
  text(d,(51,116),"3 SECTORS",18,MINT,True)
  text(d,(51,159),"Guide Patch.",34,INK,True,grotesk=True)
  text(d,(51,208),"Collect data cores.",22,MUTED)
  text(d,(51,243),"Avoid bug sentries.",22,MUTED)
  text(d,(51,278),"Unlock projects.",22,MUTED)
  text(d,(51,333),"KEYBOARD + TOUCH  •  PLAYABLE GAME",15,MINT,True)
  # Original isometric game-board vignette, matching the real game's aesthetic.
  ox,oy=850,111;tw,th=86,34
  for dept in range(8):
   for y in range(4):
    x=dept-y
    if 0<=x<5:
     X=ox+(x-y)*tw/2;Y=oy+(x+y)*th/2
     a,b,c,dd=(X,Y-th/2),(X+tw/2,Y),(X,Y+th/2),(X-tw/2,Y)
     d.polygon([dd,c,(c[0],c[1]+9),(dd[0],dd[1]+9)],fill="#193450",outline="#2E4E69")
     d.polygon([c,b,(b[0],b[1]+9),(c[0],c[1]+9)],fill="#11233C",outline="#2B4362")
     d.polygon([a,b,c,dd],fill="#1D354F" if (x+y)%2 else "#203C56",outline="#456582")
  for x,y in [(0,2),(2,1),(4,2)]:
   X=ox+(x-y)*tw/2;Y=oy+(x+y)*th/2
   d.polygon([(X,Y-35),(X+12,Y-18),(X,Y-1),(X-12,Y-18)],fill=MINT,outline=INK)
  X,Y=ox+(4-3)*tw/2,oy+(4+3)*th/2
  d.ellipse((X-31,Y-49,X+31,Y+10),outline=MINT,width=3)
  phase=i/max(1,n-1);q=.5-.5*math.cos(2*math.pi*phase)
  xp=695+315*q;yp=250+55*math.sin(math.pi*q)
  place(im,(i*2)%len(sprites),xp,yp+45,116,phase>.5)
  return im
 xs=[272,600,928]
 if kind=="projects":
  for k,(name,sub,glyph,c) in enumerate(mods):module(d,xs[k],161,name,sub,c,glyph)
 elif kind=="skills":
  # Three different machine stacks, connected by a data bus.
  for k,(name,sub,glyph,c) in enumerate(mods):
   x=xs[k];platform(d,x,174,104,c)
   for layer in range(3):
    y=151-layer*25
    d.polygon([(x-55,y),(x,y+19),(x+55,y),(x,y-19)],fill="#263D53",outline=c,width=2)
    d.polygon([(x-55,y),(x,y+19),(x,y+28),(x-55,y+10)],fill="#183247",outline="#486D80")
    for t in range(3):d.ellipse((x-15+t*12,y+7,x-10+t*12,y+12),fill=c)
   text(d,(x,223),name,24,INK,True,anchor="mm",grotesk=True)
   text(d,(x,251),sub,16,MUTED,anchor="mm")
  d.line((xs[0]+106,174,xs[1]-106,174),fill=CYAN,width=3)
  d.line((xs[1]+106,174,xs[2]-106,174),fill=VIOLET,width=3)
  for x in [400,450,750,800]:d.ellipse((x-4,170,x+4,178),fill=MINT)
 else:
  # Impact checkpoints prioritize the real metrics, not decorative illustrations.
  labels=[("40%","faster deployments","Internship CI/CD",MINT),("~25%","better responsiveness","API optimization",VIOLET),("50+","weekly users","CodeNest IDE",CYAN)]
  for k,(num,label,context,c) in enumerate(labels):
   x=xs[k];d.rounded_rectangle((x-140,92,x+140,253),radius=16,fill="#12283B",outline=c,width=2)
   text(d,(x,144),num,53,c,True,anchor="mm",grotesk=True)
   text(d,(x,194),label,19,INK,True,anchor="mm")
   text(d,(x,221),context,14,MUTED,anchor="mm")
   d.line((x-42,236,x+42,236),fill=c,width=3)
 # Mascot moves across a separate runway so text is never hidden.
 d.line((128,342,1068,342),fill="#2C5472",width=7)
 for x in range(145,1075,46):d.line((x,339,x+18,339),fill="#638AA2",width=2)
 phase=i/max(1,n-1);xp=152+910*(.5-.5*math.cos(2*math.pi*phase));flip=phase>.5
 glow(im,(xp,366),72,MINT)
 place(im,(i*2)%len(sprites),xp,373,116,flip)
 return im
def export(name,render,n,duration=90):
 frames=[render(i,n) for i in range(n)]
 # Stable global palette prevents animated color flicker and limits repository weight.
 samples=Image.new("RGB",(frames[0].width,frames[0].height*3))
 for j,k in enumerate([0,n//3,2*n//3]):samples.paste(frames[k],(0,j*frames[0].height))
 pal=samples.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
 indexed=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
 indexed[0].save(OUT/(name+".gif"),save_all=True,append_images=indexed[1:],duration=duration,loop=0,optimize=True,disposal=1)
 frames[0].save(OUT/(name+".png"))

if __name__=="__main__":
 # Portrait and game sprite sheet: actual same 3D robot, all frames from Blender.
 tile=196;sheet=Image.new("RGBA",(tile*4,tile*2))
 for i in range(8):
  spr=sprites[round(i*len(sprites)/8)%len(sprites)].copy();spr.thumbnail((tile-8,tile-8),Image.Resampling.LANCZOS)
  sheet.alpha_composite(spr,(i%4*tile+(tile-spr.width)//2,i//4*tile+tile-spr.height-5))
 sheet.save(WEB/"patch-sprites.png",optimize=True)
 portrait=Image.new("RGBA",(240,240));spr=sprites[0].copy();spr.thumbnail((220,220),Image.Resampling.LANCZOS);portrait.alpha_composite(spr,((240-spr.width)//2,(240-spr.height)//2));portrait.save(WEB/"patch-portrait.png",optimize=True)
 export("hero",hero,32,85)
 for kind in ("projects","skills","impact","quest"):export(kind,lambda i,n,k=kind:section(i,n,k),32,90)
