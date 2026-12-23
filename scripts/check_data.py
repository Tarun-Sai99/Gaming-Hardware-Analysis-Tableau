"""Check the CSV files behind the dashboard and print the figures quoted in the README.

Run from the repository root:  python scripts/check_data.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

gpus = pd.read_csv(DATA / "gpus.csv")
cpus = pd.read_csv(DATA / "cpus.csv")
benchmarks = pd.read_csv(DATA / "gpu_benchmarks.csv")
history = pd.read_csv(DATA / "gpu_price_history.csv", parse_dates=["month"])
sources = pd.read_csv(DATA / "sources.csv")

# --- Quality checks -------------------------------------------------------
assert gpus.gpu_id.is_unique, "Duplicate GPU IDs"
assert cpus.cpu_id.is_unique, "Duplicate CPU IDs"
assert not benchmarks.duplicated(["gpu_id", "test_type", "resolution"]).any(), "Duplicate benchmark rows"
assert not history.duplicated(["gpu_id", "condition", "month"]).any(), "Duplicate price rows"
for name, table in {"benchmarks": benchmarks, "history": history}.items():
    assert table.gpu_id.isin(gpus.gpu_id).all(), f"Unknown GPU in {name}"
    assert table.source_id.isin(sources.source_id).all(), f"Unknown source in {name}"

fps = benchmarks.pivot(index=["gpu_id", "test_type"], columns="resolution", values="avg_fps").dropna()
assert ((fps["1080p"] > fps["1440p"]) & (fps["1440p"] > fps["4K"])).all(), "FPS should fall as resolution rises"

# --- The two calculated fields used in Tableau ----------------------------
usable = gpus.fps_1440p_quality.eq("OK")
gpus["cost_per_frame"] = (gpus.value_price_usd / gpus.raster_fps_1440p).where(usable)
gpus["price_vs_launch"] = gpus.value_price_usd / gpus.launch_msrp_usd - 1

current = gpus[gpus.is_current_gen.eq("Yes")]
print("All checks passed\n")
print(f"GPUs: {len(gpus)}, CPUs: {len(cpus)}, price history rows: {len(history):,}")
print(f"Current-generation cards: {len(current)}, above launch price: {(current.price_vs_launch > 0).sum()}")
print(f"Median price vs launch: {current.price_vs_launch.median():+.0%}")
print("\nCost per frame at 1440p, current generation (USD):")
columns = ["gpu_name", "value_price_usd", "raster_fps_1440p", "cost_per_frame", "price_vs_launch"]
print(current.sort_values("cost_per_frame")[columns].round(2).to_string(index=False))
