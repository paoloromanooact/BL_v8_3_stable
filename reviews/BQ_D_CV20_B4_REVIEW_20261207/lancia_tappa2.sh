#!/bin/bash
# B4 stage 2: the 18 remaining blocks x D1/D3 (36 jobs), 12 in parallel, largest verification sets first; hard deadline
# 17:40 (jobs not finished are stopped and redone later; the SFT verification starts at 18:00).
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/BQ_D_CV20_B4_RUN_20261207.log; OUT=reviews/BQ_D_CV20_B4_20261207
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean $(date -Is)" >> "$LOG"; exit 1; }
echo "=== stage 2 start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
LEFT=$(( $(date -d "2026-12-07 17:40:00" +%s) - $(date +%s) ))
[ "$LEFT" -lt 1800 ] && { echo "refused: less than 30 min before 17:40" >> "$LOG"; exit 1; }
.venv/bin/python - > reviews/BQ_D_CV20_B4_REVIEW_20261207/STAGE2_JOBS.txt <<'P'
import sys; sys.path[:0]=['scripts','python']
import bq_d_cv20_b4 as F
d0, masks = F.design()
blocks = sorted((b for b in range(F.N_BLOCKS) if b not in F.stage1(masks)), key=lambda b: -int(masks[b][1].sum()))
for b in blocks:
    for m in F.MODELS:
        print(b, m)
P
cat reviews/BQ_D_CV20_B4_REVIEW_20261207/STAGE2_JOBS.txt | xargs -P 12 -L 1 bash -c 'timeout --signal=TERM --kill-after=60 '"$LEFT"' .venv/bin/python -u scripts/bq_d_cv20_b4.py --job $0 $1 --out '"$OUT"' > '"$BL"'/reviews/BQ_D_CV20_B4_job_$0_$1.log 2>&1'
.venv/bin/python scripts/bq_d_cv20_b4.py --summarize --out $OUT >> "$LOG" 2>&1
echo "=== stage 2 end $(date -Is)" >> "$LOG"
