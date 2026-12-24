#!/bin/bash
set -euo pipefail

project=$1
review=$2
cd "$project"

output=$(mktemp -d "$review/AVVIO_$(date +%Y%m%d_%H%M%S)_XXXXXX")
baseline=results/EQ8_HMI/VECTOR/ORIENTATION

printf 'Avvio pilota Bφ, %s. Risultati: %s\n' "$(date -Iseconds)" "$output"
.venv/bin/python -B scripts/eq8_hmi_vector_bridge_check.py run \
    --data "$baseline/SHARP_BP" --out "$output/SHARP_SYNOPTIC.csv"
cmp "$output/SHARP_SYNOPTIC.csv" "$baseline/SHARP_SYNOPTIC.csv"
.venv/bin/python -B - "$baseline" "$output" <<'PY'
from pathlib import Path
import csv
import json
import sys

baseline, out = map(Path, sys.argv[1:])
orientation = json.loads((baseline / "VECTOR_ORIENTATION.json").read_text())
with (out / "SHARP_SYNOPTIC.csv").open(newline="") as src:
    pairs = list(csv.DictReader(src))

lines = [
    "# Avvio del pilota Bφ",
    "",
    "Confronto SHARP–sinottica riprodotto byte per byte con il protocollo precedente.",
    "",
]
for cycle in ("24", "25"):
    matched = [row for row in pairs if row["cycle"] == cycle]
    counts = orientation["cycles"][cycle]["orientation_counts"]
    sharp = sum(row["sharp_agrees"] == "True" for row in matched)
    synoptic = sum(row["synoptic_agrees"] == "True" for row in matched)
    lines.append(f"- Ciclo {cycle}. Verso atteso in {sharp}/{len(matched)} ritagli SHARP e "
                 f"{synoptic}/{len(matched)} sinottiche abbinate. Campo medio emisferico "
                 f"integrale con verso stabile in {counts['raw'][0]}/{counts['raw'][1]} centri.")
lines.extend(["", "Fase successiva: rivedere e congelare la nuova prova descritta in PIANO_PILOTA_BPHI.md."])
(out / "BASELINE.md").write_text("\n".join(lines) + "\n")
PY
