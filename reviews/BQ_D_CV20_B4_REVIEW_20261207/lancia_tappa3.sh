#!/bin/bash
# B4 stage 3 (8 Dec, daytime): the jobs of stages 1-2 without a RESULT.json (stopped at the 17:40 deadline of 7 Dec), 12 in
# parallel, largest verification sets first; hard deadline 17:40 (the SFT verification starts at 18:00, exclusive night).
# Waits (until 10:30) for the night SFT service and the local-field fit to be over. Writes ONLY untracked files (new job
# folders, a new log): the SUMMARY.json (tracked) is rewritten later by Claude with --summarize, so the tree stays clean.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/BQ_D_CV20_B4_RUN_20261208_STAGE3.log; OUT=reviews/BQ_D_CV20_B4_20261207
LIMIT=$(date -d "today 10:30" +%s)
while systemctl --user is-active --quiet bl-sft-verify-nightly.service || systemctl --user is-active --quiet bl-bmax-fit-20261208.service; do
  [ "$(date +%s)" -ge "$LIMIT" ] && { echo "refused $(date -Is): SFT or local-field fit still active at 10:30" >> "$LOG"; exit 1; }
  sleep 60
done
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean $(date -Is)" >> "$LOG"; exit 1; }
echo "=== stage 3 start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
LEFT=$(( $(date -d "today 17:40" +%s) - $(date +%s) ))
[ "$LEFT" -lt 1800 ] && { echo "refused: less than 30 min before 17:40" >> "$LOG"; exit 1; }
.venv/bin/python - > reviews/BQ_D_CV20_B4_REVIEW_20261207/STAGE3_JOBS.txt <<'P'
import sys; sys.path[:0]=['scripts','python']
from pathlib import Path
import bq_d_cv20_b4 as F
d0, masks = F.design()
out = Path("reviews/BQ_D_CV20_B4_20261207")
jobs = [(b, m) for b in range(F.N_BLOCKS) for m in F.MODELS if not (out / f"block{b:02d}_{m}" / "RESULT.json").exists()]
for b, m in sorted(jobs, key=lambda j: -int(masks[j[0]][1].sum())):
    print(b, m)
P
echo "jobs: $(wc -l < reviews/BQ_D_CV20_B4_REVIEW_20261207/STAGE3_JOBS.txt)" >> "$LOG"
cat reviews/BQ_D_CV20_B4_REVIEW_20261207/STAGE3_JOBS.txt | xargs -P 12 -L 1 bash -c 'timeout --signal=TERM --kill-after=60 '"$LEFT"' .venv/bin/python -u scripts/bq_d_cv20_b4.py --job $0 $1 --out '"$OUT"' > '"$BL"'/reviews/BQ_D_CV20_B4_job_$0_$1.log 2>&1'
echo "=== stage 3 end $(date -Is); RESULT.json present: $(ls $OUT/block*_D*/RESULT.json | wc -l)/40" >> "$LOG"
