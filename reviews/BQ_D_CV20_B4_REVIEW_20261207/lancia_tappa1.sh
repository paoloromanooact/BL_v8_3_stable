#!/bin/bash
# B4 stage 1 (blocks 17 and 18, D1 and D3, 4 jobs in parallel), after the 5-block power run has finished; then the
# 20-block power simulation with 4 workers. Refuses with a dirty tracked tree or code different from HEAD.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/BQ_D_CV20_B4_RUN_20261207.log; OUT=reviews/BQ_D_CV20_B4_20261207
while systemctl --user is-active --quiet bl-cv5-power-20261207; do sleep 30; done
echo "=== start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean" >> "$LOG"; exit 1; }
for f in scripts/bq_d_cv20_b4.py scripts/bq_d_a3.py scripts/bq_d_cv5_power.py; do
  [ "$(git hash-object "$f")" != "$(git rev-parse HEAD:"$f")" ] && { echo "refused: $f differs from HEAD" >> "$LOG"; exit 1; }
done
for J in "17 D1" "17 D3" "18 D1" "18 D3"; do
  ( /usr/bin/time -v .venv/bin/python -u scripts/bq_d_cv20_b4.py --job $J --out $OUT > "$BL/reviews/BQ_D_CV20_B4_job_${J// /_}.log" 2>&1 ) &
done
.venv/bin/python -u scripts/bq_d_cv5_power.py --run --reps 200 --workers 4 --blocks 20 --out reviews/BQ_D_CV20_POWER_20261207 > reviews/BQ_D_CV20_POWER_RUN_20261207.log 2>&1 &
wait
.venv/bin/python scripts/bq_d_cv20_b4.py --summarize --out $OUT >> "$LOG" 2>&1
echo "=== end $(date -Is)" >> "$LOG"
