#!/bin/bash
# SFT verification, the last pair (4920, estimated 15,119 MB > the 14 GiB per-process cap of register item 16): ISOLATED run,
# one process, estimated-memory budget 16 GiB, started only with MemAvailable >= 18 GiB (expected peak ~15.1-15.6 GB from
# the rss/estimate ratio of the 47 done pairs, + ~2.5 GiB margin). NOTA_ESECUZIONE_NOTTI.md §5 (declared deviation, resources
# only, decided before any measurement of the verification pairs). Every evening at 18:00 (timer bl-sft-verify-isolata) until
# the run log says complete; waits until 21:00 for a clean tree, no other bl-* service and the memory; deadline 09:00. Then BT
# at once (lancia_bt.sh), as in the nightly launcher.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/SFT_VERIFY_RUN_20261207.log
DEV=/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201/META.json
grep -q '"status": "complete"' "$LOG" 2>/dev/null && { echo "=== $(date -Is) verification already complete: nothing to do (isolated launcher)" >> "$LOG"; exit 0; }
LIMIT=$(date -d "today 21:00" +%s)
while :; do
  WHY=""
  [ -n "$(git status --porcelain --untracked-files=no)" ] && WHY="tracked tree not clean"
  for u in $(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v '^bl-sft-verify'); do
    WHY="$WHY; $u still active (exclusive night)"
  done
  AVAIL=$(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo)
  [ "$AVAIL" -lt 18 ] && WHY="$WHY; MemAvailable ${AVAIL} GiB < 18 (isolated pair 4920)"
  [ -z "$WHY" ] && break
  [ "$(date +%s)" -ge "$LIMIT" ] && { echo "refused at $(date -Is): $WHY (gave up at 21:00; retried tomorrow 18:00)" >> "$LOG"; exit 1; }
  echo "waiting $(date -Is): $WHY" >> "$LOG"; sleep 300
done
echo "=== isolated start $(date -Is) HEAD $(git rev-parse HEAD); MemAvailable ${AVAIL} GiB; workers 1, budget 16 GiB (NOTA_ESECUZIONE_NOTTI.md §5)" >> "$LOG"
.venv/bin/python scripts/sft_observed_verify_run.py --check --register docs/SFT_OBSERVED_CHOICE_REGISTER.md \
  --receipt docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json --development-meta $DEV --out reviews/SFT_VERIFY_RUN_20261207 >> "$LOG" 2>&1 || exit 1
/usr/bin/time -v .venv/bin/python -u scripts/sft_observed_verify_run.py --run --register docs/SFT_OBSERVED_CHOICE_REGISTER.md \
  --receipt docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json --development-meta $DEV --out reviews/SFT_VERIFY_RUN_20261207 \
  --workers 1 --mem-gb 16 >> "$LOG" 2>&1
RC=$?; echo "=== end $(date -Is) EXIT $RC" >> "$LOG"
if [ $RC -eq 0 ] && tail -40 "$LOG" | grep -q '"status": "complete"'; then
  echo "=== verification complete: BT launched $(date -Is) (log reviews/BT_HMI_RUN.log)" >> "$LOG"
  "$BL/reviews/SFT_VERIFY_TOOLS_20261207/lancia_bt.sh"; echo "=== BT launcher exit $?" >> "$LOG"
fi
exit $RC
