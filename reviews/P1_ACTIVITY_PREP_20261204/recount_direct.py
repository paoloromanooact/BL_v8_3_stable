"""Recount the completed P1 synthetic run, without refitting any data."""
import json
from pathlib import Path
from statistics import NormalDist

from scipy.stats import binomtest

root = Path(__file__).with_name("DIRECT_20261204")
cfg = json.loads((root / "CONFIG.json").read_text())
saved = json.loads((root / "LIMITS.json").read_text())
n = cfg["n"]
expected = {(s, j) for s in cfg["scenarios"] for j in range(n)}
splits = []
for split in range(2):
    rows = [json.loads(line) for line in (root / f"SPLIT{split}.jsonl").read_text().splitlines()]
    assert len(rows) == len(expected)
    assert {(r["scenario"], r["replica"]) for r in rows} == expected
    assert {r["split"] for r in rows} == {split}
    splits.append({s: [r["statistic"] for r in rows if r["scenario"] == s]
                   for s in cfg["scenarios"]})

critical = {s: sorted(abs(t) if t is not None else float("inf") for t in values)[saved["rank"] - 1]
            for s, values in splits[0].items()}
assert critical == saved["per_scenario_limit"] and max(critical.values()) == saved["common_limit"]
results = {}
for scenario, records in splits[1].items():
    result = dict(failed=sum(t is None for t in records))
    for label, limit in (("normal", NormalDist().inv_cdf(.975)), ("calibrated", saved["common_limit"])):
        covered = sum(t is not None and abs(t) <= limit for t in records)
        ci = binomtest(covered, n).proportion_ci(method="exact")
        result[label] = dict(covered=covered, total=n, ci95=[float(ci.low), float(ci.high)])
    results[scenario] = result
summary = dict(checked_records=sum(len(values) for split in splits for values in split.values()),
               limits=saved, verification=results)
(root / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary))
