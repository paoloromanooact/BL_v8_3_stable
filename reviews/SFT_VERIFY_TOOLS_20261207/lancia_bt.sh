#!/bin/bash
# BT-HMI on the 48 verification pairs (docs/PROTOCOL_BT_HMI.md, frozen 11c857a): the single computation, started
# automatically by lancia_verifica_sft.sh as soon as the verification run is complete (or by hand). The gates of
# scripts/bt_hmi_verify.py decide (BT receipt, verification META complete with 48 pairs, MAIN.csv SHA, no SFT summary
# folder anywhere, clean tree). Refuses if a BT result folder already exists (one computation). Writes only untracked
# files: reviews/BT_HMI_RESULT_<date>/ and its own log (so the SFT morning check never prints BT verdicts). Claude commits
# the BT result BEFORE launching lancia_riepilogo_sft.sh.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/BT_HMI_RUN.log; RUN=reviews/SFT_VERIFY_RUN_20261207; OUT=reviews/BT_HMI_RESULT_$(date +%Y%m%d)
ls -d reviews/BT_HMI_RESULT_* >/dev/null 2>&1 && { echo "refused $(date -Is): a BT result folder already exists" >> "$LOG"; exit 1; }
echo "=== BT start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
.venv/bin/python -u scripts/bt_hmi_verify.py --run --verify-dir $RUN --out $OUT >> "$LOG" 2>&1
RC=$?; echo "=== BT end $(date -Is) EXIT $RC" >> "$LOG"; exit $RC
