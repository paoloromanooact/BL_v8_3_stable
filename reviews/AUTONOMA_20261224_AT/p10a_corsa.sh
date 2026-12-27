#!/bin/bash
# P10a run (frozen protocol docs/PROTOCOL_EQ8_P10A.md): one process, one BLAS thread; writes its exit code in p10a_corsa.log.
cd /home/gianluca/BL_v8_3_stable || exit 1
LOG=reviews/AUTONOMA_20261224_AT/p10a_corsa.log
echo "$(date -Is) avvio di P10a" >> "$LOG"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python -u scripts/eq8_p10a.py run >> results/EQ8_P10A/run.log 2>&1
rc=$?
echo "$(date -Is) P10a terminato con codice $rc" >> "$LOG"
exit $rc
