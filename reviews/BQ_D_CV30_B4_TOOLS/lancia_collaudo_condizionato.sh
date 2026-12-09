#!/bin/bash
# Night 9 -> 10 Dec 2026: full B4-30 collaudo (lancia_b4_30.sh full, deadline next 09:00) ONLY if the pilot passed 4/4
# (blocks 23, 27, 7, 25 with D1 and D3 both "established"; criterion agreed by Gianluca and Codex on 9 Dec). Otherwise it
# writes the reason in the run log and starts nothing. The pilot summary is kept as SUMMARY_PILOT.json (full overwrites SUMMARY.json).
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
OUT=reviews/BQ_D_CV30_B4_20261209; LOG=$BL/reviews/BQ_D_CV30_B4_RUN.log
systemctl --user is-active --quiet bl-b4-30-pilota && { echo "=== conditional full $(date -Is): pilot still running, not started" >> "$LOG"; exit 1; }
WHY=$(python3 - "$OUT/SUMMARY.json" <<'P'
import json, sys
try:
    s = json.load(open(sys.argv[1]))
except Exception as e:
    print(f"pilot summary unreadable ({e})"); sys.exit()
expected = [7, 23, 25, 27]
jobs = s.get("jobs", {})
ok = (
    s.get("required") == 4 and s.get("n_complete") == 4 and s.get("passed") is True
    and sorted(s.get("complete_pairs", [])) == expected
    and all(jobs.get(f"{block}_{model}", {}).get("status") == "established"
            for block in expected for model in ("D1", "D3"))
)
print("" if ok else f"pilot not passed: n_complete {s.get('n_complete')}/{s.get('required')}, blocks {s.get('blocks_run')}")
P
) || { echo "=== conditional full $(date -Is): pilot summary check failed - full collaudo NOT started" >> "$LOG"; exit 1; }
[ -n "$WHY" ] && { echo "=== conditional full $(date -Is): $WHY - full collaudo NOT started" >> "$LOG"; exit 0; }
cp "$OUT/SUMMARY.json" "$OUT/SUMMARY_PILOT.json" || { echo "=== conditional full $(date -Is): pilot summary copy failed - full collaudo NOT started" >> "$LOG"; exit 1; }
echo "=== conditional full $(date -Is): pilot 4/4 - full collaudo started" >> "$LOG"
exec "$BL/reviews/BQ_D_CV30_B4_TOOLS/lancia_b4_30.sh" full "tomorrow 09:00"
