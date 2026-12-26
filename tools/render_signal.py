"""Create an animated GIF from GitHub contribution calendar data."""
from datetime import date
import json
import math
import os
from pathlib import Path
import urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
W,H=1200,285
BG="#0A1020"; MINT="#67F5CF"; WHITE="#F5F7FF"; TEXT="#A5B4CC"
LEVELS=["#1A273C","#215950","#248E75","#3DC6A0","#67F5CF"]

def font(size,bold=False):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",size)
    except OSError:
        return ImageFont.load_default(size=size)

def fetch():
    login=os.environ["GITHUB_LOGIN"]
    token=os.environ["GH_TOKEN"]
    query="""query($login:String!){
      user(login:$login){
        contributionsCollection{
          contributionCalendar{
            totalContributions
            weeks{contributionDays{date weekday contributionCount}}
          }
        }
      }
    }"""
    request=urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query":query,"variables":{"login":login}}).encode(),
        headers={"Authorization":"Bearer "+token,"Content-Type":"application/json","User-Agent":"profile-contribution-signal"},
        method="POST",
    )
    with urllib.request.urlopen(request,timeout=30) as result:
        data=json.load(result)
    if data.get("errors") or not data.get("data",{}).get("user"):
        raise RuntimeError("GitHub did not return valid contribution calendar data.")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def render(calendar,output):
    weeks=calendar["weeks"][-53:]
    days=[d for w in weeks for d in w["contributionDays"]]
    max_count=max((d["contributionCount"] for d in days),default=0)
    newest=max((d["date"] for d in days),default="")
    if not days or not newest:
        raise RuntimeError("GitHub returned an empty contribution calendar.")
    count=calendar["totalContributions"]
    step=18
    left=40; top=109
    width=(len(weeks)-1)*step+13
    frames=[]
    for frame in range(50):
        im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
        d.rounded_rectangle((1,1,W-2,H-2),radius=22,outline="#26364F",width=2)
        d.text((40,24),"CONTRIBUTION SIGNAL",font=font(20,True),fill=MINT)
        d.text((40,55),f"{count:,} contributions in the GitHub calendar",font=font(22,True),fill=WHITE)
        d.text((1160,29),"GITHUB CONTRIBUTION CALENDAR",font=font(15),fill=TEXT,anchor="ra")
        d.text((1160,59),f"Through {newest}",font=font(16),fill=TEXT,anchor="ra")
        for wi,week in enumerate(weeks):
            x=left+wi*step
            for day in week["contributionDays"]:
                y=top+day["weekday"]*step
                c=day["contributionCount"]
                level=0 if c==0 else min(4, max(1,math.ceil(4*math.log1p(c)/math.log1p(max_count))))
                d.rounded_rectangle((x,y,x+13,y+13),radius=3,fill=LEVELS[level])
        scan = left-20+(width+40)*(frame/49)
        if left <= scan <= left+width:
            d.line((scan,top-8,scan,top+127),fill="#D0FFF1",width=2)
        d.text((40,251),"Less",font=font(15),fill=TEXT)
        for j,col in enumerate(LEVELS):
            sx=91+19*j
            d.rounded_rectangle((sx,251,sx+13,264),radius=3,fill=col)
        d.text((193,251),"More",font=font(15),fill=TEXT)
        d.text((1160,252),"Each square represents one day  ·  Color intensity is relative",font=font(15),fill=TEXT,anchor="ra")
        frames.append(im)
    output.parent.mkdir(parents=True,exist_ok=True)
    frames[0].save(output,save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=True,disposal=2)

if __name__=="__main__":
    render(fetch(),ROOT/"assets"/"contribution-signal.gif")
    # Publish the README image only after a successful render; never show a broken link.
    readme = ROOT / "README.md"
    marker = "<!-- OPTIONAL LIVE SIGNAL: see SETUP.md to activate the real GitHub activity visualization. -->"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        if marker in text:
            image = '<p align="center">\n  <img src="assets/contribution-signal.gif" width="100%" alt="Animated GitHub contribution calendar based on actual GitHub contribution data." />\n</p>'
            readme.write_text(text.replace(marker, image, 1), encoding="utf-8")
