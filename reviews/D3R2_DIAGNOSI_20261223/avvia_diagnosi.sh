#!/bin/bash
# D3-R2 diagnosis (decision of Gianluca, 23/12 17:55): wait for the end of D1 of D3-R, then refit 11 synthetic D1 replicates
# (8 failed, 1 unstable, 2 successful controls) with the instrumented fit. Synthetic records only; nothing in results/.
cd /home/gianluca/BL_v8_3_stable || exit 1
while systemctl --user is-active --quiet bl-d3-ora; do sleep 60; done
echo "$(date -Iseconds) avvio diagnosi" >> reviews/D3R2_DIAGNOSI_20261223/STATO_DIAGNOSI
.venv/bin/python -u scripts/eq8_d3r2_diagnosi.py --reps 3 4 38 32 49 56 69 71 16 0 1 --procs 11 \
    >> reviews/D3R2_DIAGNOSI_20261223/diagnosi.log 2>&1
echo "$(date -Iseconds) fine diagnosi, codice $?" >> reviews/D3R2_DIAGNOSI_20261223/STATO_DIAGNOSI
