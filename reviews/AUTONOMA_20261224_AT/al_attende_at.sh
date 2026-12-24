#!/bin/bash
# A-L run (docs/PROTOCOL_EQ8_AL.md, frozen after Codex ACCETTO): chained after A-T (programme sections 2 and 5). Waits until
# at_corsa.log ends with "A-T terminato con codice N"; with N != 0 it stops without running. Then runs the frozen script once:
# the script itself waits for the S5 lock (no gap between release and acquisition), holds it for the whole run, checks S5_DONE,
# the A-T exit line, FREEZE_AT.json and RUN_RECEIPT_AT.json with the expected verified products and the absence of stop lines. No deadline (Gianluca 24/12). Resume by
# key after an interruption (rerun this script). Writes its own exit code in al_corsa.log.
cd /home/gianluca/BL_v8_3_stable || exit 1
S5=results/EQ8_SSN/S5_LONG
ATLOG=reviews/AUTONOMA_20261224_AT/at_corsa.log
LOG=reviews/AUTONOMA_20261224_AT/al_corsa.log
mkdir -p results/EQ8_AL
echo "$(date -Is) in attesa della fine di A-T" >> "$LOG"
while true; do
  last=$(grep -v '^\s*$' "$ATLOG" 2>/dev/null | tail -1)
  if [[ "$last" =~ A-T\ terminato\ con\ codice\ ([0-9]+) ]]; then
    code=${BASH_REMATCH[1]}
    break
  fi
  sleep 60
done
if [ "$code" != "0" ]; then
  echo "$(date -Is) A-T terminato con codice $code: A-L non parte (anello a monte fallito)" >> "$LOG"
  echo "$(date -Is) A-L terminato con codice 90" >> "$LOG"
  exit 90
fi
echo "$(date -Is) A-T riuscito: avvio di A-L (il processo attende e tiene il lock S5 per tutta la corsa)" >> "$LOG"
.venv/bin/python -u scripts/eq8_al_bayes.py run --procs 12 >> results/EQ8_AL/run.log 2>&1
rc=$?
echo "$(date -Is) A-L terminato con codice $rc" >> "$LOG"
exit $rc
