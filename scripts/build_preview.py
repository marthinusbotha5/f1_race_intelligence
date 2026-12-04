"""Generate a compact project cover image for the GitHub README."""
from pathlib import Path
from matplotlib import get_data_path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets/portfolio_preview.png"
W,H=1500,760
image=Image.new("RGB",(W,H))
pixels=image.load()
for y in range(H):
    for x in range(W):
        # Muted corner-to-corner navy gradient.
        blend=0.52*y/H+0.27*x/W
        pixels[x,y]=(
            int(9+16*blend),
            int(14+20*blend),
            int(23+27*blend)
        )
d=ImageDraw.Draw(image)
fonts = Path(get_data_path()) / "fonts" / "ttf"
F=lambda s:ImageFont.truetype(str(fonts / "DejaVuSans.ttf"),s)
B=lambda s:ImageFont.truetype(str(fonts / "DejaVuSans-Bold.ttf"),s)
def rrect(xy,fill,outline=None,r=20,width=1):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)
red="#FF425D";grey="#A7B4C7";amber="#F2B64F";white="#F8F9FC"
# Kicker and headline
d.rounded_rectangle((72,66,208,73),radius=4,fill=red)
d.text((72,92),"MONZA / 2024   •   MACHINE LEARNING RESEARCH",font=B(23),fill="#F4899C")
d.text((72,151),"RACE",font=B(91),fill=white)
d.text((72,242),"INTELLIGENCE",font=B(91),fill=white)
d.text((75,361),"From regression mathematics to race strategy decisions",font=F(30),fill="#B7C4D4")

# Three metric cards
cards=[
    ("0.9325 s","HOLDOUT RMSE"),
    ("4,768","STRATEGIES SEARCHED"),
    ("15.29 s","PIT-LOSS BREAK EVEN"),
]
for i,(value,label) in enumerate(cards):
    x=72+i*460
    rrect((x,440,x+428,562),"#172335",outline="#354157",r=16,width=2)
    d.text((x+24,459),value,font=B(41),fill=white)
    d.text((x+24,523),label,font=B(16),fill="#96A5BA")

# strategy
d.text((73,603),"MODEL-OPTIMAL ONE STOP",font=B(19),fill="#C5D1DF")
x0=72; x1=1428
bar_y=643;bar_h=50
hard_w=int((x1-x0)*28/53)
rrect((x0,bar_y,x0+hard_w,bar_y+bar_h),"#A9B7C8",r=9)
rrect((x0+hard_w+5,bar_y,x1,bar_y+bar_h),amber,r=9)
d.text((x0+28,bar_y+13),"HARD  ·  28 LAPS",font=B(19),fill="#101722")
d.text((x0+hard_w+34,bar_y+13),"MEDIUM  ·  25 LAPS",font=B(19),fill="#101722")
d.line((72,721,1427,721),fill="#475368",width=2)
d.text((72,729),"RESEARCH PROTOTYPE  /  HISTORICAL OPENF1 DATA  /  NOT OFFICIAL RACE ADVICE",
       font=F(14),fill="#8292A6")
OUT.parent.mkdir(exist_ok=True)
image.save(OUT,optimize=True)
print(OUT)
