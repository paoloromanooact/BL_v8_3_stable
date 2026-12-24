#!/bin/bash
# D3-R2 diagnosis, remedy S4b (24/12, autonomous session; the only further attempt agreed with Codex, S4_ESITO): same 11
# synthetic D1 replicates, variant b of the penalized search. Synthetic records only; nothing in results/.
cd /home/gianluca/BL_v8_3_stable || exit 1
echo "$(date -Iseconds) avvio diagnosi S4b" >> reviews/D3R2_DIAGNOSI_20261223/S4B/STATO_S4B
.venv/bin/python -u scripts/eq8_d3r2_diagnosi_s4.py --variant b --reps 3 4 38 32 49 56 69 71 16 0 1 --procs 11 \
    >> reviews/D3R2_DIAGNOSI_20261223/S4B/diagnosi_s4b.log 2>&1
echo "$(date -Iseconds) fine diagnosi S4b, codice $?" >> reviews/D3R2_DIAGNOSI_20261223/S4B/STATO_S4B
