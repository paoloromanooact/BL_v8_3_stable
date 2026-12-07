#!/bin/bash
# SFT verification on the 48 reserved pairs (frozen register 5967f98, item 16): from 18:00, exclusive night, at most 2
# processes with a TOTAL estimated-memory budget of 14 GiB (--mem-gb, see NOTA_ESECUZIONE_MEMORIA.md), >= 30 GiB available at start; deadline 09:00 (default of the runner); resumable.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/SFT_VERIFY_RUN_20261207.log
DEV=/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201/META.json
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean $(date -Is)" >> "$LOG"; exit 1; }
echo "=== start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
for u in bl-b4-stage1-20261207 bl-b4-stage2-20261207 bl-bmax-a4v2-20261207 bl-bmax-a4-20261207 bl-joy-concordance-20261207 bl-cv5-power-20261207; do
  systemctl --user is-active --quiet "$u" && { echo "refused: $u still active (exclusive night)" >> "$LOG"; exit 1; }
done
AVAIL=$(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo)
[ "$AVAIL" -lt 30 ] && { echo "refused: MemAvailable ${AVAIL} GiB < 30" >> "$LOG"; exit 1; }
echo "=== MemAvailable ${AVAIL} GiB" >> "$LOG"
.venv/bin/python scripts/sft_observed_verify_run.py --check --register docs/SFT_OBSERVED_CHOICE_REGISTER.md \
  --receipt docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json --development-meta $DEV --out reviews/SFT_VERIFY_RUN_20261207 >> "$LOG" 2>&1 || exit 1
/usr/bin/time -v .venv/bin/python -u scripts/sft_observed_verify_run.py --run --register docs/SFT_OBSERVED_CHOICE_REGISTER.md \
  --receipt docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json --development-meta $DEV --out reviews/SFT_VERIFY_RUN_20261207 \
  --workers 2 --mem-gb 14 >> "$LOG" 2>&1
RC=$?; echo "=== end $(date -Is) EXIT $RC" >> "$LOG"; exit $RC
