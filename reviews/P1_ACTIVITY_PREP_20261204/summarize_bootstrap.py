"""Summarize paired coverage and cost from the P1 development run."""
import json
from pathlib import Path
from statistics import median

p = Path(__file__).with_name("PILOT_BOOTSTRAP.jsonl")
rows = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
for method in ("direct", "bootstrap"):
    intervals = [row[method] for row in rows if row.get(method) is not None]
    covered = sum(low <= 0 <= high for low, high in intervals)
    widths = [high - low for low, high in intervals]
    print(f"{method}: valid={len(intervals)}/{len(rows)}, covered={covered}/{len(rows)}, "
          f"median width={median(widths):.4f}" if widths else f"{method}: no valid cases")
if rows:
    print("inner failures:", sum(row.get("failures", 0) for row in rows))
    speed = [row["worker_seconds"] for row in rows if "worker_seconds" in row]
    if speed:
        print(f"median worker seconds per outer case: {median(speed):.2f}")
