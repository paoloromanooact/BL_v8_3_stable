#!/bin/bash
# SFT verification summary (descriptive reading of §8) — ONLY after BT: refuses unless a BT result on this verification run is
# committed (reviews/BT_HMI_RESULT_*/RESULT.json tracked in HEAD and naming the same MAIN.csv SHA); output fixed under
# reviews/SFT_VERIFY_SUMMARY_<date> (the BT gate refuses if such a folder exists before BT, BT §1).
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
RUN=reviews/SFT_VERIFY_RUN_20261207; OUT=reviews/SFT_VERIFY_SUMMARY_$(date +%Y%m%d)
[ -n "$(git status --porcelain --untracked-files=no)" ] && { echo "refused: tracked tree not clean"; exit 1; }
BT=$(git ls-files 'reviews/BT_HMI_RESULT_*/RESULT.json' | tail -1)
[ -z "$BT" ] && { echo "refused: no committed BT result (BT must run before the SFT reading)"; exit 1; }
M=$(sha256sum $RUN/MAIN.csv | cut -d' ' -f1)
grep -q "\"verify_main_sha256\": \"$M\"" "$BT" || { echo "refused: the committed BT result refers to a different MAIN.csv"; exit 1; }
[ -e "$OUT" ] && { echo "refused: $OUT exists"; exit 1; }
.venv/bin/python scripts/sft_observed_summary.py --run $RUN --set verification --out $OUT
