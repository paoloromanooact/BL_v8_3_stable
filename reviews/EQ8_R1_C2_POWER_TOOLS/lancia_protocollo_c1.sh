#!/bin/bash
# Amendment C1 run: paired R1/C2 replicates with the corrected empirical generator, then the summary.
set -euo pipefail
cd /home/gianluca/BL_v8_3_stable
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
printf 'Protocollo C1: avvio delle repliche (%s)\n' "$(date -Is)"
.venv/bin/python -B scripts/eq8_hmi_protocolC1.py power --procs 12
.venv/bin/python -B scripts/eq8_hmi_protocolC1.py summary
printf 'Protocollo C1: riepilogo completo (%s)\n' "$(date -Is)"
