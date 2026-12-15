#!/bin/bash
set -euo pipefail
cd /home/gianluca/BL_v8_3_stable
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
b_unit=bl-eq8-potenza-B-dopoA.service
printf 'Protocollo C: in attesa della fine di %s (%s)\n' "$b_unit" "$(date -Is)"
while systemctl --user is-active --quiet "$b_unit"; do
    sleep 60
done
# The variant-B launcher can exit zero after a failed subcommand.
# Require both successful summaries and their expected record counts.
.venv/bin/python -B - <<'PY'
import json
from pathlib import Path

log = Path("reviews/EQ8_R1_C2_POWER_direct.log").read_text().split("power direct start")[-1]
base = Path("results/EQ8_HMI/R1/POWER")
for level in ("R1", "C2"):
    if f"{level} power exit 0" not in log or f"{level} summary exit 0" not in log:
        raise SystemExit(f"Protocollo C in attesa: variante B {level} senza conferma di completamento")
    summary = json.loads((base / f"POWER_{level}_direct.json").read_text())
    if summary["level"] != level or summary["n_replicates"] != 10991:
        raise SystemExit(f"Protocollo C in attesa: riepilogo variante B {level} incompleto")
PY
printf 'Protocollo C: variante B completata, avvio delle repliche (%s)\n' "$(date -Is)"
.venv/bin/python -B scripts/eq8_hmi_protocolC.py power --procs 12
.venv/bin/python -B scripts/eq8_hmi_protocolC.py summary
printf 'Protocollo C: riepilogo completo (%s)\n' "$(date -Is)"
