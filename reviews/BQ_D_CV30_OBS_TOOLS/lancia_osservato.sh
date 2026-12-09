#!/bin/bash
# Observed D3 - D1 with 30 blocks (docs/PROTOCOL_BQ_D_CV30.md, once frozen): the 60 jobs of scripts/bq_d_cv30_observed.py
# without RESULT.json, up to 12 in parallel, largest verification sets first; deadline DEADLINE (argument 1, e.g.
# "tomorrow 09:00"): every job gets the time left to the deadline, none starts with < 20 min left. Every job re-checks the
# receipt gates itself (the tilt is read only inside --job). Refuses with another bl-* job, a dirty tree or no receipt.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
DL=$(date -d "${1:?deadline}" +%s); OUT=reviews/BQ_D_CV30_OBSERVED; LOG=$BL/reviews/BQ_D_CV30_OBSERVED_RUN.log
[ -f docs/PROTOCOL_BQ_D_CV30_FREEZE.json ] || { echo "refused: no freeze receipt $(date -Is)" >> "$LOG"; exit 1; }
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean $(date -Is)" >> "$LOG"; exit 1; }
OTHER=$(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v '^bl-cv30-oss')
[ -n "$OTHER" ] && { echo "refused: other bl-* job active ($(echo $OTHER)) $(date -Is)" >> "$LOG"; exit 1; }
echo "=== observed start $(date -Is) HEAD $(git rev-parse HEAD) deadline $(date -d @$DL -Is)" >> "$LOG"
.venv/bin/python - > reviews/BQ_D_CV30_OBS_TOOLS/JOBS.txt <<'P'
import sys; sys.path[:0] = ['scripts', 'python']
from pathlib import Path
import bq_d_cv30_b4 as F
d0, masks = F.design()
out = Path("reviews/BQ_D_CV30_OBSERVED")
jobs = [(b, m) for b in range(F.N_BLOCKS) for m in F.MODELS if not (out / f"block{b:02d}_{m}" / "RESULT.json").exists()]
for b, m in sorted(jobs, key=lambda j: -int(masks[j[0]][1].sum())):
    print(b, m)
P
echo "jobs: $(wc -l < reviews/BQ_D_CV30_OBS_TOOLS/JOBS.txt)" >> "$LOG"
xargs -r -P 12 -L 1 bash -c 'L=$(( '"$DL"' - $(date +%s) )); [ $L -lt 1200 ] && { echo "not started (less than 20 min to the deadline): $0 $1" >> '"$LOG"'; exit 0; }
  timeout --signal=TERM --kill-after=60 $L .venv/bin/python -u scripts/bq_d_cv30_observed.py --job $0 $1 --out '"$OUT"' > '"$BL"'/reviews/BQ_D_CV30_OBSERVED_job_$0_$1.log 2>&1' \
  < reviews/BQ_D_CV30_OBS_TOOLS/JOBS.txt
.venv/bin/python scripts/bq_d_cv30_observed.py --summarize --out $OUT >> "$LOG" 2>&1
echo "=== observed end $(date -Is)" >> "$LOG"
