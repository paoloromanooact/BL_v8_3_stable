#!/bin/bash
# A-T run (docs/PROTOCOL_EQ8_AT.md, frozen 24/12): waits for S5 to finish (S5_DONE, then the S5 lock free), then runs the frozen
# script once, without deadline (Gianluca 24/12). The script itself holds the S5 lock for the whole run and refuses to start
# without S5_DONE; resume by key after an interruption (rerun this script).
cd /home/gianluca/BL_v8_3_stable || exit 1
S5=results/EQ8_SSN/S5_LONG
LOG=reviews/AUTONOMA_20261224_AT/at_corsa.log
echo "$(date -Is) in attesa di S5_DONE" >> "$LOG"
until [ -e "$S5/S5_DONE" ]; do sleep 60; done
until flock -n "$S5/run.lock" true; do sleep 30; done
echo "$(date -Is) S5 finito, lock libero: avvio di A-T" >> "$LOG"
.venv/bin/python -u scripts/eq8_at_bayes.py run --procs 8 >> results/EQ8_AT/run.log 2>&1
rc=$?
echo "$(date -Is) A-T terminato con codice $rc" >> "$LOG"
exit $rc
