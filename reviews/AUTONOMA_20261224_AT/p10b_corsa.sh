#!/bin/bash
# P10b run (frozen protocol docs/PROTOCOL_EQ8_P10B.md), 12 processes, one BLAS thread each; writes its exit code in p10b_corsa.log.
cd /home/gianluca/BL_v8_3_stable || exit 1
LOG=reviews/AUTONOMA_20261224_AT/p10b_corsa.log
echo "$(date -Is) avvio di P10b" >> "$LOG"
mkdir -p results/EQ8_P10B
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python -u scripts/eq8_p10b.py run --procs 12 >> results/EQ8_P10B/run.log 2>&1
rc=$?
echo "$(date -Is) P10b terminato con codice $rc" >> "$LOG"
exit $rc
