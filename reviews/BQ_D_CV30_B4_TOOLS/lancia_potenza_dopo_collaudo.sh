#!/bin/bash
# Night 9 -> 10 Dec 2026: power study of D3 - D1 with 30 blocks (bq_d_cv5_power.py --run --blocks 30, 200 reps per k, 12
# workers) ONLY after the full B4-30 collaudo has ended with 30/30 pairs established (SUMMARY.json: required 30, n_complete 30,
# passed). Never alongside B4: waits while bl-b4-30-full is active. Hard deadline 09:00 on 10 Dec (timeout); if it is reached
# the folder keeps REPS.jsonl without SUMMARY.json = study incomplete (the threshold T is then not fixed in the morning).
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/BQ_D_CV30_POWER_RUN_20261209.log; SUM=reviews/BQ_D_CV30_B4_20261209/SUMMARY.json
OUT=reviews/BQ_D_CV30_POWER_20261209; DL=$(date -d "2026-12-10 09:00" +%s)
while systemctl --user is-active --quiet bl-b4-30-full.service || systemctl --user is-active --quiet bl-b4-30-pilota.service; do
  [ "$(date +%s)" -ge "$DL" ] && { echo "=== $(date -Is): deadline reached while B4 was still running - power NOT started" >> "$LOG"; exit 0; }
  sleep 300
done
WHY=$(python3 - "$SUM" <<'P'
import json, sys
try:
    s = json.load(open(sys.argv[1]))
except Exception as e:
    print(f"collaudo summary unreadable ({e})"); sys.exit()
expected = list(range(30))
jobs = s.get("jobs", {})
ok = (
    s.get("required") == 30 and s.get("n_complete") == 30 and s.get("passed") is True
    and sorted(s.get("complete_pairs", [])) == expected
    and all(jobs.get(f"{block}_{model}", {}).get("status") == "established"
            for block in expected for model in ("D1", "D3"))
)
print("" if ok else f"collaudo not passed: n_complete {s.get('n_complete')}/{s.get('required')}")
P
) || { echo "=== $(date -Is): collaudo summary check failed - power NOT started" >> "$LOG"; exit 1; }
[ -n "$WHY" ] && { echo "=== $(date -Is): $WHY - power NOT started" >> "$LOG"; exit 0; }
L=$(( DL - $(date +%s) )); [ $L -lt 1800 ] && { echo "=== $(date -Is): less than 30 min to 09:00 - power NOT started" >> "$LOG"; exit 0; }
echo "=== power start $(date -Is) HEAD $(git rev-parse HEAD), collaudo 30/30, time left ${L}s" >> "$LOG"
timeout --signal=TERM --kill-after=60 $L .venv/bin/python -u scripts/bq_d_cv5_power.py --run --blocks 30 --reps 200 --workers 12 --out "$OUT" >> "$LOG" 2>&1
echo "=== power end $(date -Is) EXIT $? (complete only if $OUT/SUMMARY.json exists)" >> "$LOG"
