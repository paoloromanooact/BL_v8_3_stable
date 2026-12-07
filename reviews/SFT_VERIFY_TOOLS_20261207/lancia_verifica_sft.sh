#!/bin/bash
# SFT verification on the 48 reserved pairs (frozen register 5967f98, item 16): from 18:00, exclusive night, at most 2
# processes with a TOTAL estimated-memory budget of 14 GiB (--mem-gb, see NOTA_ESECUZIONE_MEMORIA.md); deadline 09:00 (default of
# the runner); resumable. Started EVERY evening at 18:00 by the timer bl-sft-verify-nightly until the run is complete
# (NOTA_ESECUZIONE_NOTTI.md): waits until 21:00 for a clean tracked tree, no other BL unit and MemAvailable >= 16 GiB
# (the frozen >= 30 GiB cannot be met on this 31 GiB machine), checking every 5 min.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/SFT_VERIFY_RUN_20261207.log
DEV=/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201/META.json
grep -q '"status": "complete"' "$LOG" 2>/dev/null && { echo "=== $(date -Is) verification already complete: nothing to do" >> "$LOG"; exit 0; }
LIMIT=$(date -d "today 21:00" +%s)
while :; do
  WHY=""
  [ -n "$(git status --porcelain --untracked-files=no)" ] && WHY="tracked tree not clean"
  for u in $(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v '^bl-sft-verify'); do
    WHY="$WHY; $u still active (exclusive night)"
  done
  AVAIL=$(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo)
  [ "$AVAIL" -lt 16 ] && WHY="$WHY; MemAvailable ${AVAIL} GiB < 16"
  [ -z "$WHY" ] && break
  [ "$(date +%s)" -ge "$LIMIT" ] && { echo "refused at $(date -Is): $WHY (gave up at 21:00; retried tomorrow 18:00)" >> "$LOG"; exit 1; }
  echo "waiting $(date -Is): $WHY" >> "$LOG"; sleep 300
done
echo "=== start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
echo "=== MemAvailable ${AVAIL} GiB" >> "$LOG"
.venv/bin/python scripts/sft_observed_verify_run.py --check --register docs/SFT_OBSERVED_CHOICE_REGISTER.md \
  --receipt docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json --development-meta $DEV --out reviews/SFT_VERIFY_RUN_20261207 >> "$LOG" 2>&1 || exit 1
/usr/bin/time -v .venv/bin/python -u scripts/sft_observed_verify_run.py --run --register docs/SFT_OBSERVED_CHOICE_REGISTER.md \
  --receipt docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json --development-meta $DEV --out reviews/SFT_VERIFY_RUN_20261207 \
  --workers 2 --mem-gb 14 >> "$LOG" 2>&1
RC=$?; echo "=== end $(date -Is) EXIT $RC" >> "$LOG"
# verification complete -> the BT computation at once (BT §1: BT before any SFT reading); its verdicts go to its own log
if [ $RC -eq 0 ] && tail -40 "$LOG" | grep -q '"status": "complete"'; then
  echo "=== verification complete: BT launched $(date -Is) (log reviews/BT_HMI_RUN.log)" >> "$LOG"
  "$BL/reviews/SFT_VERIFY_TOOLS_20261207/lancia_bt.sh"; echo "=== BT launcher exit $?" >> "$LOG"
fi
exit $RC
