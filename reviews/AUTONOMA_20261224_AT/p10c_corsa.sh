#!/bin/bash
# P10c run (frozen protocol docs/PROTOCOL_EQ8_P10C.md), 12 processes, one BLAS thread each; writes its exit code in p10c_corsa.log.
cd /home/gianluca/BL_v8_3_stable || exit 1
LOG=reviews/AUTONOMA_20261224_AT/p10c_corsa.log
echo "$(date -Is) avvio di P10c" >> "$LOG"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python -u scripts/eq8_p10c.py run --procs 12 >> results/EQ8_P10C/run.log 2>&1
rc=$?
echo "$(date -Is) P10c terminato con codice $rc" >> "$LOG"
exit $rc
