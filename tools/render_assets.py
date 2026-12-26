"""Render the original profile GIFs. Python 3 + Pillow; see SETUP.md."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
W = 1200
FONT_DIR = Path("/usr/share/fonts/truetype/artifacts")
SP = FONT_DIR / "space-grotesk"
INTER = FONT_DIR / "inter"
MINT = "#67F5CF"
BLUE = "#7F8CFF"
WHITE = "#F5F7FF"
MUTED = "#9EABC9"
BG = "#0A1020"
EDGE = "#26364F"

def font(path, size):
    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.truetype("DejaVuSans.ttf", size)

def title(size): return font(SP / "SpaceGrotesk_700Bold.ttf", size)
def regular(size): return font(INTER / "Inter_400Regular.ttf", size)
def semibold(size): return font(INTER / "Inter_700Bold.ttf", size)
def label(d, xy, value, f, fill, anchor=None):
    d.text(xy, value, font=f, fill=fill, anchor=anchor)

def lerp_color(a, b, p):
    a = tuple(bytes.fromhex(a[1:])); b = tuple(bytes.fromhex(b[1:]))
    return tuple(round(x + (y-x)*p) for x,y in zip(a,b))

def glow(d, xy, r, color, strength=1.0):
    x, y = xy
    for rad, blend in [(r+7,.10),(r+4,.21),(r+2,.43),(r,1)]:
        d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=lerp_color(BG,color,min(1,blend*strength)))

def base(h):
    im = Image.new("RGB",(W,h),BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,W-2,h-2),radius=22,outline=EDGE,width=2)
    return im,d

def hero(i, n):
    im,d=base(350)
    t=i/n * 2 * math.pi
    # Grid confined to right system area.
    for x in range(740,1186,28):
        d.line((x,18,x,332),fill="#121D30",width=1)
    for y in range(24,341,28):
        d.line((735,y,1182,y),fill="#121D30",width=1)
    # Left editorial hierarchy.
    d.rounded_rectangle((44,37,56,49),radius=6,fill=MINT)
    label(d,(70,34),"PUNE, INDIA  /  SOFTWARE ENGINEER",semibold(18),MINT)
    label(d,(43,82),"Aditya",title(80),WHITE)
    label(d,(43,158),"Karmalkar",title(80),WHITE)
    label(d,(47,265),"Build products. Engineer reliable systems.",regular(24),MUTED)
    label(d,(47,305),"AI  /  FULL-STACK  /  CLOUD",semibold(18),BLUE)
    # Split visual and technical identity.
    d.line((697,38,697,312),fill="#23324A",width=2)
    cx,cy=949,176
    for r in (71,117,143):
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline="#273A53",width=2)
    for a in range(0,360,15):
        q=math.radians(a)
        p1=(cx+math.cos(q)*138,cy+math.sin(q)*138)
        p2=(cx+math.cos(q)*145,cy+math.sin(q)*145)
        d.line((*p1,*p2),fill="#344A64",width=2)
    # Fixed domain nodes. Draw animated light before labels so it never covers type.
    nodes=[(949,58,"AI",MINT),(1067,176,"CLOUD",BLUE),(949,294,"DEVOPS",MINT),(831,176,"WEB",BLUE)]
    for x,y,name,c in nodes:
        d.line((cx,cy,x,y),fill="#273952",width=2)
    for r, speed, offset,c in [(143,1,0,MINT),(71,-1,math.pi/2,BLUE)]:
        a=t*speed+offset
        for k in range(6,0,-1):
            trail=a-k*.06*speed
            x=cx+r*math.cos(trail); y=cy+r*math.sin(trail)
            d.ellipse((x-2,y-2,x+2,y+2),fill=lerp_color(BG,c,.16+(.75*(7-k)/6)))
        glow(d,(cx+r*math.cos(a),cy+r*math.sin(a)),4,c)
    for x,y,name,c in nodes:
        d.rounded_rectangle((x-43,y-17,x+43,y+17),radius=9,fill="#101E33",outline="#39506A",width=2)
        label(d,(x,y),name,semibold(14),c,anchor="mm")
    hexagon=[(cx+math.cos(math.radians(a))*54,cy+math.sin(math.radians(a))*54) for a in (30,90,150,210,270,330)]
    d.polygon(hexagon,fill="#10283A",outline=MINT)
    d.line(hexagon+[hexagon[0]],fill=MINT,width=2)
    label(d,(cx,cy-2),"AK",title(38),WHITE,anchor="mm")
    return im

def pipeline(i,n):
    im,d=base(206)
    t=i/n
    label(d,(47,27),"HOW I BUILD",semibold(20),MINT)
    label(d,(1153,29),"From idea to deployment",regular(17),MUTED,anchor="ra")
    points=[(120,"Design","Architecture"),(440,"Build","Implementation"),(760,"Validate","Tests & review"),(1080,"Deploy","Cloud & delivery")]
    y=103
    d.line((points[0][0],y,points[-1][0],y),fill="#253950",width=5)
    # Signal packet follows the pipeline. Ease the final return by fading.
    p=(t*1.13)
    if p <= 1:
        x=points[0][0]+p*(points[-1][0]-points[0][0])
        d.line((points[0][0],y,x,y),fill="#2E766F",width=4)
        for k in range(5):
            xx=x-k*8
            if xx>=points[0][0]:
                d.ellipse((xx-3,y-3,xx+3,y+3),fill=lerp_color(BG,MINT,(5-k)/5))
        glow(d,(x,y),5,MINT)
    for idx,(x,a,b) in enumerate(points):
        active=(p>=idx/3 and p<=1.07)
        d.ellipse((x-19,y-19,x+19,y+19),fill="#122A38" if active else "#101A2B",outline=MINT if active else "#53627A",width=2)
        label(d,(x,y+1),str(idx+1),semibold(17),MINT if active else WHITE,anchor="mm")
        label(d,(x,145),a,title(25),WHITE,anchor="mm")
        label(d,(x,175),b,regular(16),MUTED,anchor="mm")
    return im

def export(name,f,n,duration):
    frames=[f(i,n) for i in range(n)]
    frames[0].save(OUT/(name+".gif"),save_all=True,append_images=frames[1:],duration=duration,loop=0,optimize=True,disposal=2)
    frames[0].save(OUT/(name+".png"))

if __name__ == "__main__":
    export("identity",hero,72,70)
    export("build-loop",pipeline,64,80)
