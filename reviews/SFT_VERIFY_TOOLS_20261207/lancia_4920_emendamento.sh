#!/bin/bash
# SFT verification, pair 4920 under docs/AMENDMENT_SFT_VERIFY_4920.md (frozen): serial variant, one process, with the desktop
# open; started in a systemd unit whose MemoryMax is fixed from the measured peak (+2 GiB). Waits for a clean tracked tree, no
# other bl-* service and MemAvailable >= NEED_GIB (argument 1). Then: status line in the verification log (so the other
# launchers see "complete") and BT at once (lancia_bt.sh). The BT result is committed before the SFT summary.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
NEED=${1:?usage: lancia_4920_emendamento.sh NEED_GIB (8)}
LOG=$BL/reviews/SFT_VERIFY_RUN_20261207.log
grep -q '"status": "complete"' "$LOG" 2>/dev/null && { echo "=== $(date -Is) verification already complete (amendment launcher)" >> "$LOG"; exit 0; }
while :; do
  WHY=""
  [ -n "$(git status --porcelain --untracked-files=no)" ] && WHY="tracked tree not clean"
  for u in $(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v -E '^bl-sft-(verify|4920)'); do
    WHY="$WHY; $u still active"
  done
  AVAIL=$(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo)
  [ "$AVAIL" -lt "$NEED" ] && WHY="$WHY; MemAvailable ${AVAIL} GiB < ${NEED}"
  [ -z "$WHY" ] && break
  echo "waiting $(date -Is): $WHY (amendment 4920)" >> "$LOG"; sleep 300
done
echo "=== amendment 4920 start $(date -Is) HEAD $(git rev-parse HEAD); MemAvailable ${AVAIL} GiB" >> "$LOG"
/usr/bin/time -v .venv/bin/python -u scripts/sft_verify_4920_amendment.py --run >> "$LOG" 2>&1
RC=$?; echo "=== amendment 4920 end $(date -Is) EXIT $RC" >> "$LOG"
if [ $RC -eq 0 ] && tail -40 "$LOG" | grep -q '"status": "complete"'; then
  echo "=== verification complete: BT launched $(date -Is) (log reviews/BT_HMI_RUN.log)" >> "$LOG"
  "$BL/reviews/SFT_VERIFY_TOOLS_20261207/lancia_bt.sh"; echo "=== BT launcher exit $?" >> "$LOG"
fi
exit $RC
