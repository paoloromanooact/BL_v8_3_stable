#!/bin/bash
# B4 with 30 blocks on synthetic responses: "pilot" (blocks 23, 27, 7, 25 x D1/D3) or "full" (the jobs without RESULT.json),
# up to 12 in parallel, largest verification sets first. Hard deadline DEADLINE (argument 2, e.g. "today 17:40"): every job gets
# the time LEFT TO THE DEADLINE when it starts (fix of the 7 Dec launcher bug), and a job is not started with < 20 min left.
# Writes only untracked files (results folder, logs). Refuses with another bl-* job or a dirty tree.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
MODE=${1:?pilot|full}; DL=$(date -d "${2:?deadline}" +%s); OUT=reviews/BQ_D_CV30_B4_20261209; LOG=$BL/reviews/BQ_D_CV30_B4_RUN.log
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean $(date -Is)" >> "$LOG"; exit 1; }
OTHER=$(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v '^bl-b4-30')
[ -n "$OTHER" ] && { echo "refused: other bl-* job active ($(echo $OTHER)) $(date -Is)" >> "$LOG"; exit 1; }
echo "=== $MODE start $(date -Is) HEAD $(git rev-parse HEAD) deadline $(date -d @$DL -Is)" >> "$LOG"
.venv/bin/python - "$MODE" > reviews/BQ_D_CV30_B4_TOOLS/JOBS_$MODE.txt <<'P'
import sys; sys.path[:0] = ['scripts', 'python']
from pathlib import Path
import bq_d_cv30_b4 as F
d0, masks = F.design()
blocks = F.PILOT if sys.argv[1] == "pilot" else range(F.N_BLOCKS)
out = Path("reviews/BQ_D_CV30_B4_20261209")
jobs = [(b, m) for b in blocks for m in F.MODELS if not (out / f"block{b:02d}_{m}" / "RESULT.json").exists()]
for b, m in sorted(jobs, key=lambda j: -int(masks[j[0]][1].sum())):
    print(b, m)
P
echo "jobs: $(wc -l < reviews/BQ_D_CV30_B4_TOOLS/JOBS_$MODE.txt)" >> "$LOG"
xargs -r -P 12 -L 1 bash -c 'L=$(( '"$DL"' - $(date +%s) )); [ $L -lt 1200 ] && { echo "not started (less than 20 min to the deadline): $0 $1" >> '"$LOG"'; exit 0; }
  timeout --signal=TERM --kill-after=60 $L .venv/bin/python -u scripts/bq_d_cv30_b4.py --job $0 $1 --out '"$OUT"' > '"$BL"'/reviews/BQ_D_CV30_B4_job_$0_$1.log 2>&1' \
  < reviews/BQ_D_CV30_B4_TOOLS/JOBS_$MODE.txt
REQ=$([ "$MODE" = pilot ] && echo 4 || echo 30)
.venv/bin/python scripts/bq_d_cv30_b4.py --summarize --out $OUT --required $REQ >> "$LOG" 2>&1
echo "=== $MODE end $(date -Is)" >> "$LOG"
