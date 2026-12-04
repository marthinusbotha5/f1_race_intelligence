"""Rebuild figures and handwriting excerpts used by the research report.

Run: python scripts/create_report_assets.py
By default, regenerate the charts and reuse the bundled handwritten excerpts.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.model import LapTimeModel
from src.simulation import simulate_race
from src.optimisation import optimise_strategies, sensitivity_curve

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--handwritten-notes", type=Path, metavar="PDF",
                    help="regenerate the bundled excerpts from the original 13-page PDF")
args = parser.parse_args()

ASSETS=ROOT/"assets"
ASSETS.mkdir(exist_ok=True)
WHITE="#ffffff"; INK="#192636"; MUTED="#5c6878"
RED="#dc3b52"; HARD="#6d7e96"; MED="#e8ab42"; LITE="#eef1f5"
plt.rcParams.update({
    "font.family":"DejaVu Sans",
    "font.size":10,
    "axes.labelcolor":INK,
    "axes.edgecolor":"#b9c5d0",
    "axes.titleweight":"bold",
    "axes.titlesize":13,
    "xtick.color":MUTED,
    "ytick.color":MUTED,
    "figure.facecolor":WHITE,
    "axes.facecolor":WHITE,
    "axes.spines.top":False,
    "axes.spines.right":False,
    "grid.color":"#dbe1e8",
    "savefig.facecolor":WHITE
})

def finish(filename):
    plt.tight_layout(pad=1.6)
    plt.savefig(ASSETS/filename,dpi=200,bbox_inches="tight")
    plt.close()

data=pd.read_pickle(ROOT/"data/processed/monza_2024_regression.pk1")
model=LapTimeModel.load(ROOT/"data/processed/advanced_model.npz")
opt=optimise_strategies(model,22,5)

fig,ax=plt.subplots(figsize=(10,4))
for comp,color in [("HARD",HARD),("MEDIUM",MED),("SOFT",RED)]:
    sub=data[data["compound"]==comp]
    ax.scatter(sub["tyre_age"],sub["lap_duration"],s=13,alpha=.43,
               label=f"{comp} (n={len(sub)})",color=color,rasterized=True)
ax.set(xlabel="Tyre age (laps)",ylabel="Lap duration (s)",
       title="Recorded Monza laps after preliminary cleaning")
ax.grid(alpha=.65)
ax.legend(frameon=False,loc="upper right",ncol=3,fontsize=9)
finish("01_actual_laps.png")

names=["Tyre age","Race lap","Compound","Drivers","Quadratic","Interaction"]
rmses=[1.2479,.8970,.8876,.5715,.5698,.5682]
fig,ax=plt.subplots(figsize=(10,3.7))
bars=ax.barh(names[::-1],rmses[::-1],color=[RED]+[HARD]*5,height=.62)
for b,v in zip(bars,rmses[::-1]):
    ax.text(b.get_width()+.025,b.get_y()+b.get_height()/2,f"{v:.4f}",
            va="center",fontsize=10,color=INK)
ax.set(xlim=(0,1.43),xlabel="Training RMSE (seconds)",
       title="Model fit improved most with race lap and driver effects")
ax.grid(axis="x",alpha=.55)
finish("02_model_ladder.png")

fig,ax=plt.subplots(figsize=(9,4))
w=.34; xx=np.arange(2)
a=ax.bar(xx-w/2,[1.1678,.8845],width=w,color=HARD,label="Train")
b=ax.bar(xx+w/2,[1.5318,.9325],width=w,color=RED,label="Held-out")
for bars in (a,b):
    for bar in bars:
        ax.annotate(f"{bar.get_height():.3f}",
                    (bar.get_x()+bar.get_width()/2,bar.get_height()),
                    xytext=(0,7),textcoords="offset points",
                    ha="center",color=INK,fontsize=10)
ax.set_xticks(xx,["Tyre age only","Advanced model"])
ax.set_ylim(0,1.85); ax.set_ylabel("RMSE (seconds)")
ax.set_title("Group-held-out stint validation (744 train / 183 test)")
ax.legend(frameon=False);ax.grid(axis="y",alpha=.6)
finish("03_holdout_rmse.png")

one=simulate_race(model,opt.by_stops[1].strategy,22)
two=simulate_race(model,opt.by_stops[2].strategy,22)
fig,ax=plt.subplots(figsize=(10,3.9))
ax.plot(one.laps["race_lap"],one.laps["predicted_lap_time"],
        color=HARD,lw=2.4,label="One stop · HARD 28 → MEDIUM 25")
ax.plot(two.laps["race_lap"],two.laps["predicted_lap_time"],
        color=RED,lw=2,label="Two stops · MEDIUM 15 → HARD 19 → HARD 19")
ax.axvline(28,color=HARD,ls="--",lw=1,alpha=.8)
ax.set(xlabel="Race lap",ylabel="Predicted lap time (s)",
       title="Lap-time predictions of the two leading strategies")
ax.legend(frameon=False,loc="upper right",fontsize=8)
ax.grid(alpha=.55)
finish("04_strategy_pace.png")

losses=np.linspace(5,35,200)
sens,br=sensitivity_curve(opt.by_stops[1],opt.by_stops[2],losses)
fig,ax=plt.subplots(figsize=(10,3.9))
ax.plot(losses,sens["one_stop_total"],c=HARD,lw=2.4,label="One stop")
ax.plot(losses,sens["two_stop_total"],c=RED,lw=2.4,label="Two stops")
ax.axvline(br,color="#3d526a",ls="--",lw=1.5)
ax.text(br+.5,ax.get_ylim()[1]-3.5,f"Break-even ≈ {br:.2f} s",
        fontsize=9,color=INK)
ax.scatter([22,22],
           [opt.by_stops[1].total_seconds,opt.by_stops[2].total_seconds],
           s=45,color=[HARD,RED],zorder=5)
ax.set(xlabel="Effective pit-stop loss (seconds)",
       ylabel="Predicted race time (s)",
       title="A strategy decision that depends on one assumption")
ax.legend(frameon=False);ax.grid(alpha=.55)
finish("05_pit_sensitivity.png")

excerpts=[
    (2,"note_01_surprising_slope.png",(0.09,0.82,0.94,0.996)),
    (6,"note_02_matrix_derivation.png",(0.10,0.48,0.91,0.82)),
    (11,"note_03_strategy_objective.png",(0.10,0.26,0.94,0.86)),
    (12,"note_04_pit_break_even.png",(0.10,0.74,0.94,0.995)),
]
if args.handwritten_notes is not None:
    import pymupdf

    with pymupdf.open(args.handwritten_notes) as notes:
        for pg,out,frac in excerpts:
            page=notes[pg]
            rect=page.rect
            clip=pymupdf.Rect(rect.x0+frac[0]*rect.width,
                           rect.y0+frac[1]*rect.height,
                           rect.x0+frac[2]*rect.width,
                           rect.y0+frac[3]*rect.height)
            pix=page.get_pixmap(matrix=pymupdf.Matrix(3,3),clip=clip,alpha=False)
            pix.save(ASSETS/out)
print(f"Report assets are available in {ASSETS}.")
