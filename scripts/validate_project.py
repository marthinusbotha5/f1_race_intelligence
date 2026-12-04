"""Quick reproducibility check: python scripts/validate_project.py"""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from src.model import LapTimeModel
from src.optimisation import optimise_strategies, sensitivity_curve
from src.simulation import simulate_race

model=LapTimeModel.load(ROOT/"data/processed/advanced_model.npz")
opt=optimise_strategies(model,22,5)
sim=simulate_race(model,opt.best.strategy,22)
_,br=sensitivity_curve(opt.by_stops[1],opt.by_stops[2],
                       __import__("numpy").array([22]))
assert opt.count==4768
assert abs(sim.total_seconds-4521.034358256357)<.001
assert abs(opt.by_stops[2].total_seconds-4527.740672398778)<.001
assert abs(br-15.293685857575)<.005
print("Model features:",", ".join(model.features))
print("Strategies searched:",opt.count)
print("Representative best:", " -> ".join(f"{stint.compound} {stint.laps}" for stint in opt.best.strategy))
print(f"One-stop: {opt.by_stops[1].total_seconds:.2f} s")
print(f"Two-stop: {opt.by_stops[2].total_seconds:.2f} s")
print(f"Break-even pit penalty: {br:.2f} s")
print("Core model and simulation checks: PASS")
