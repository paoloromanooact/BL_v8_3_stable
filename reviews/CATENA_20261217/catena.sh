#!/bin/bash
# Automatic chain of 17 Dec 2026 (Gianluca: "arma la catena automatica, e sempre revisionati mutuamente con codex"):
# 1) wait for the end of H6 SSN; 2) Codex recount of H6 SSN; 3) step A, stage arise (frozen receipt required);
# 4) Codex recount of A arise; 5) commit and push of the products (Claude's chain; Codex never uses Git).
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
D=reviews/CATENA_20261217; LOG=$D/catena.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "$(date -Is) catena avviata" >> $LOG
while systemctl --user is-active --quiet bl-eq8-h6-ssn.service; do sleep 60; done
echo "$(date -Is) H6 SSN finito: $(tail -1 reviews/EQ8_H6_SSN_RUN.log)" >> $LOG
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_H6_SSN.txt - \
  < reviews/NOTE_CODEX/EQ8_H6_SSN_RICONTEGGIO_20261217_PER_CODEX.txt > $D/codex_h6_ssn.log 2>&1
echo "$(date -Is) riconteggio Codex H6 SSN: exit $?" >> $LOG
if [ ! -f results/EQ8_A_BAYES/ARISE/FREEZE_A.json ]; then echo "$(date -Is) ARISE non congelato: catena ferma" >> $LOG; exit 1; fi
.venv/bin/python -u scripts/eq8_a_bayes.py run --stage arise --procs 14 > reviews/EQ8_A_ARISE_RUN.log 2>&1
echo "$(date -Is) A arise: exit $?" >> $LOG
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_A_ARISE.txt - \
  < reviews/NOTE_CODEX/EQ8_A_ARISE_RICONTEGGIO_20261217_PER_CODEX.txt > $D/codex_a_arise.log 2>&1
echo "$(date -Is) riconteggio Codex A arise: exit $?" >> $LOG
git add results/EQ8_HMI/H6_SSN reviews/EQ8_H6_SSN_RUN.log results/EQ8_A_BAYES/ARISE reviews/EQ8_A_ARISE_RUN.log $D \
  && git commit -q -m "Automatic chain of 17 Dec: H6 SSN products and Codex recount, step A stage arise run and Codex recount (to be read and documented by Claude)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
echo "$(date -Is) commit e push: exit $?" >> $LOG
echo "$(date -Is) catena finita" >> $LOG
