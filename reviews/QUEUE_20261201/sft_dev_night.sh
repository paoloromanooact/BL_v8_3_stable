#!/bin/bash
# SFT development run (frozen §4 sample, 24 development HARPs), night of 1 -> 2 Dec 2026, EXCLUSIVE (Codex/user, 30 Nov):
# not before 18:00; refused if any BQ SMC/fit process is running; up to 3 single-thread processes, memory budget 9.5 GiB;
# deadline 09:00 (pairs still running are stopped and redone the next night with the same command: per-pair resume).
# Rate before the first completed pair: cost pilot SUMMARY_R2 (7.256e-08 s per cell-second).
cd /home/gianluca/BL_v8_3_stable || exit 1
Q=reviews/QUEUE_20261201
OUT=reviews/SFT_DEV_RUN_20261201
log() { echo "$(date -Is) $*" >> $Q/sft_dev_night.log; }
log "armed; waiting for 2026-12-01T18:00"
until [ "$(date +%s)" -ge "$(date -d '2026-12-01 18:00' +%s)" ]; do sleep 60; done
if ps -eo args | grep -E "bq_cv_psi_smc\.py|bq_full_posterior\.py|bq_smc_stability\.py|night_blocks\.py" | grep -v grep >/dev/null; then
  log "NOT STARTED: a BQ process is running (the night is exclusive)"; exit 2
fi
log "MemAvailable $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) GiB; git $(git rev-parse --short HEAD); tracked changes: $(git status --porcelain --untracked-files=no | wc -l)"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 nice -n 5 \
  .venv/bin/python -u scripts/sft_observed_dev_run.py --run --out $OUT --workers 3 --mem-gb 9.5 \
  --deadline 2026-12-02T09:00 --rate 7.256e-08 >> $Q/sft_dev_run.out 2>&1
log "sft dev run exit $?"
log "sft dev night completed"
