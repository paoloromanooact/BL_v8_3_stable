#!/bin/bash
# SECOND NIGHT (2 -> 3 Dec), written by Claude's automatic start of 2 Dec 09:17. Same runner, same output folder
# (reviews/SFT_DEV_RUN_20261201, per-pair resume of the 10 saved pairs). Only change: --mem-gb 5.8 in the runner's
# ESTIMATED units, because night 1 measured a peak RSS 1.05-1.55 x the estimate (12.7 GB for the largest pair): 5.8 x 1.55
# ~ 9 GiB real, the agreed budget. The runner code is unchanged (its configuration hash protects the resume).
# SFT development run (frozen §4 sample, 24 development HARPs), EXCLUSIVE nights (Codex/user, 30 Nov; technical go on
# bce9b53 and 65eb128): first night 1 -> 2 Dec, second night 2 -> 3 Dec for the remaining pairs (per-pair resume, same OUT).
#   setsid nohup bash reviews/QUEUE_20261201/sft_dev_night.sh 2026-12-01 &    (second night: 2026-12-02)
# Not before 18:00 of that day; refused if any BQ SMC/fit process is running or if MemAvailable < 10 GiB (budget 9 GiB
# plus 1 GiB margin, agreed 30 Nov); up to 3 single-thread processes; deadline 09:00 next day (pairs still running are
# stopped and redone the next night). Rate before the first completed pair: cost pilot SUMMARY_R2 (7.256e-08 s per
# cell-second). Runs in the dedicated worktree /home/gianluca/BL_wt_sft (clean tracked tree, data/sharp symlinked to
# the main repository), so that uncommitted edits in the main tree do not block the freeze gate.
DAY=${1:-2026-12-02}
cd /home/gianluca/BL_wt_sft || exit 1
Q=reviews/QUEUE_20261202
OUT=reviews/SFT_DEV_RUN_20261201
END=$(date -d "$DAY + 1 day" +%Y-%m-%d)T09:00
log() { echo "$(date -Is) $*" >> $Q/sft_dev_night.log; }
log "armed for the night $DAY 18:00 -> $END"
until [ "$(date +%s)" -ge "$(date -d "$DAY 18:00" +%s)" ]; do sleep 60; done
if ps -eo args | grep -E "bq_cv_psi_smc\.py|bq_full_posterior\.py|bq_smc_stability\.py|night_blocks\.py" | grep -v grep >/dev/null; then
  log "NOT STARTED: a BQ process is running (the night is exclusive)"; exit 2
fi
AV=$(awk '/MemAvailable/{printf "%.1f", $2/1048576}' /proc/meminfo)
log "MemAvailable $AV GiB; git $(git rev-parse --short HEAD); tracked changes: $(git status --porcelain --untracked-files=no | wc -l)"
if awk -v a="$AV" 'BEGIN{exit !(a < 10.0)}'; then
  log "NOT STARTED: MemAvailable $AV GiB < 10 GiB (budget 9 + 1 margin)"; exit 3
fi
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 nice -n 5 \
  /home/gianluca/BL_v8_3_stable/.venv/bin/python -u scripts/sft_observed_dev_run.py --run --out $OUT --workers 3 --mem-gb 5.8 \
  --deadline $END --rate 7.256e-08 >> $Q/sft_dev_run.out 2>&1
log "sft dev run exit $?"
log "sft dev night $DAY completed"
