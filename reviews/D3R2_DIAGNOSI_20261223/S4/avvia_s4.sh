#!/bin/bash
# D3-R2 diagnosis, remedy S4 (24/12, autonomous session): same 11 synthetic D1 replicates, constrained fit + relaxed success.
cd /home/gianluca/BL_v8_3_stable || exit 1
echo "$(date -Iseconds) avvio diagnosi S4" >> reviews/D3R2_DIAGNOSI_20261223/S4/STATO_S4
.venv/bin/python -u scripts/eq8_d3r2_diagnosi_s4.py --reps 3 4 38 32 49 56 69 71 16 0 1 --procs 11 \
    >> reviews/D3R2_DIAGNOSI_20261223/S4/diagnosi_s4.log 2>&1
echo "$(date -Iseconds) fine diagnosi S4, codice $?" >> reviews/D3R2_DIAGNOSI_20261223/S4/STATO_S4
