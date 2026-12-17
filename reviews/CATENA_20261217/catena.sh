#!/bin/bash
# Automatic chain of 17 Dec 2026 (Gianluca: "arma la catena automatica, e sempre revisionati mutuamente con codex"),
# rev. 2 after Codex's MODIFICO (RISPOSTA_CODEX_CATENA.txt). Every step checks the previous one and stops otherwise:
# 1) H6 SSN: unit result "success", EXIT 0 in the log, run receipt present and its product SHA-256 matching;
# 2) Codex recount of H6 SSN: JSON written by this run and an explicit ACCETTO;
# 3) step A, stage arise (freeze receipt required): EXIT 0, run receipt and product SHA-256 matching;
# 4) Codex recount of A arise: JSON written by this run and an explicit ACCETTO;
# 5) commit and push of the products (Claude's chain; Codex never uses Git); catena.log is not committed here.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
D=reviews/CATENA_20261217; LOG=$D/catena.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
say() { echo "$(date -Is) $*" >> "$LOG"; }
stop() { say "FERMA: $*"; exit 1; }

receipt_ok() {  # $1 = run receipt; products are in its directory
  .venv/bin/python - "$1" <<'PY'
import hashlib, json, sys
from pathlib import Path
r = Path(sys.argv[1])
rec = json.loads(r.read_text())
bad = [p for p, h in rec["products"].items()
       if hashlib.sha256((r.parent / p).read_bytes()).hexdigest() != h]
sys.exit(1 if bad or not rec["products"] else 0)
PY
}

accepted() {  # $1 = Codex answer, $2 = JSON that must be newer than $3
  [ -s "$1" ] && [ -s "$2" ] && [ "$2" -nt "$3" ] || return 1
  head -c 400 "$1" | grep -q "ACCETTO" && ! head -c 400 "$1" | grep -q -E "MODIFICO|RESPINGO"
}

state() { systemctl --user show -p ActiveState --value bl-eq8-h6-ssn.service 2>/dev/null; }

say "catena avviata"
start=$(date +%s)
while :; do
  s=$(state)
  [ -z "$s" ] && stop "bus o unità H6 non raggiungibili"
  [ "$s" = "inactive" ] || [ "$s" = "failed" ] && break
  [ $(( $(date +%s) - start )) -gt 43200 ] && stop "H6 SSN non finito entro 12 ore"
  sleep 60
done
[ "$(systemctl --user show -p Result --value bl-eq8-h6-ssn.service)" = "success" ] || stop "unità H6 SSN non riuscita"
tail -1 reviews/EQ8_H6_SSN_RUN.log | grep -q "^EXIT 0$" || stop "log H6 SSN senza EXIT 0"
receipt_ok results/EQ8_HMI/H6_SSN/RUN_RECEIPT_H6.json || stop "ricevuta di corsa H6 SSN assente o impronte diverse"
say "H6 SSN finito e verificato"

touch $D/.t_h6
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_H6_SSN.txt - \
  < reviews/NOTE_CODEX/EQ8_H6_SSN_RICONTEGGIO_20261217_PER_CODEX.txt > $D/codex_h6_ssn.log 2>&1 || stop "codex H6 SSN: errore"
accepted $D/RISPOSTA_CODEX_H6_SSN.txt $D/RICONTEGGIO_CODEX_H6_SSN.json $D/.t_h6 || stop "riconteggio H6 SSN senza JSON nuovo o senza ACCETTO"
say "riconteggio Codex H6 SSN: ACCETTO"

[ -f results/EQ8_A_BAYES/ARISE/FREEZE_A.json ] || stop "A arise non congelato"
.venv/bin/python -u scripts/eq8_a_bayes.py run --stage arise --procs 14 > reviews/EQ8_A_ARISE_RUN.log 2>&1 \
  || stop "A arise: errore della corsa"
receipt_ok results/EQ8_A_BAYES/ARISE/RUN_RECEIPT_A.json || stop "ricevuta di corsa A arise assente o impronte diverse"
say "A arise finito e verificato"

touch $D/.t_a
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_A_ARISE.txt - \
  < reviews/NOTE_CODEX/EQ8_A_ARISE_RICONTEGGIO_20261217_PER_CODEX.txt > $D/codex_a_arise.log 2>&1 || stop "codex A arise: errore"
accepted $D/RISPOSTA_CODEX_A_ARISE.txt $D/RICONTEGGIO_CODEX_A_ARISE.json $D/.t_a || stop "riconteggio A arise senza JSON nuovo o senza ACCETTO"
say "riconteggio Codex A arise: ACCETTO"

git add results/EQ8_HMI/H6_SSN reviews/EQ8_H6_SSN_RUN.log results/EQ8_A_BAYES/ARISE reviews/EQ8_A_ARISE_RUN.log \
    $D/RISPOSTA_CODEX_H6_SSN.txt $D/RICONTEGGIO_CODEX_H6_SSN.json $D/RISPOSTA_CODEX_A_ARISE.txt \
    $D/RICONTEGGIO_CODEX_A_ARISE.json $D/codex_h6_ssn.log $D/codex_a_arise.log || stop "git add"
git commit -q -m "Automatic chain of 17 Dec: H6 SSN products with Codex's recount (ACCETTO), step A stage arise run with Codex's recount (ACCETTO); to be read and documented by Claude

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || stop "git commit"
git push -q || stop "git push"
say "commit e push riusciti; catena finita"
