#!/bin/bash
# A-T-V run (docs/PROTOCOL_EQ8_ATV.md, frozen after Codex ACCETTO): chained after A-L (programme sections 2 and 5). Waits until
# al_corsa.log ends with "A-L terminato con codice N"; with N != 0 it stops without running. Then runs the frozen script once:
# the script itself waits for the S5 lock (no gap between release and acquisition), holds it for the whole run, checks S5_DONE,
# the A-L exit line, FREEZE_AL.json and RUN_RECEIPT_AL.json with the expected verified products and the absence of stop lines. No deadline (Gianluca 24/12). Resume by
# key after an interruption (rerun this script). Writes its own exit code in atv_corsa.log.
cd /home/gianluca/BL_v8_3_stable || exit 1
S5=results/EQ8_SSN/S5_LONG
ALLOG=reviews/AUTONOMA_20261224_AT/al_corsa.log
LOG=reviews/AUTONOMA_20261224_AT/atv_corsa.log
mkdir -p results/EQ8_ATV
echo "$(date -Is) in attesa della fine di A-L" >> "$LOG"
while true; do
  last=$(grep -v '^\s*$' "$ALLOG" 2>/dev/null | tail -1)
  if [[ "$last" =~ A-L\ terminato\ con\ codice\ ([0-9]+) ]]; then
    code=${BASH_REMATCH[1]}
    break
  fi
  sleep 60
done
if [ "$code" != "0" ]; then
  echo "$(date -Is) A-L terminato con codice $code: A-T-V non parte (anello a monte fallito)" >> "$LOG"
  echo "$(date -Is) A-T-V terminato con codice 90" >> "$LOG"
  exit 90
fi
echo "$(date -Is) A-L riuscito: avvio di A-T-V (il processo attende e tiene il lock S5 per tutta la corsa)" >> "$LOG"
.venv/bin/python -u scripts/eq8_atv_lik.py run --procs 12 >> results/EQ8_ATV/run.log 2>&1
rc=$?
echo "$(date -Is) A-T-V terminato con codice $rc" >> "$LOG"
exit $rc
