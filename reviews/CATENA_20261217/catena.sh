#!/bin/bash
# Automatic chain of 17 Dec 2026 (Gianluca: "arma la catena automatica, e sempre revisionati mutuamente con codex"),
# rev. 3 after Codex's two MODIFICO (RISPOSTA_CODEX_CATENA.txt, _R2.txt). Every step checks the previous one and stops
# with "FERMA: ..." in catena.log otherwise:
# 1) H6 SSN: unit finished (bus calls with timeout, 12 h limit checked first), EXIT 0 in the log, run receipt with the
#    exact product set, matching product SHA-256 and matching freeze-receipt SHA-256;
# 2) Codex recount of H6 SSN: answer and JSON newer than a marker, first line an explicit ACCETTO, no MODIFICO or
#    RESPINGO anywhere, valid JSON;
# 3) step A, stage arise (freeze receipt required): exit 0 and run receipt verified as in 1);
# 4) Codex recount of A arise with the rule of 2);
# 5) commit limited to the authorised paths, then push (Claude's chain; Codex never uses Git); catena.log not committed.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
D=reviews/CATENA_20261217; LOG=$D/catena.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
say() { echo "$(date -Is) $*" >> "$LOG"; }
stop() { say "FERMA: $*"; exit 1; }

receipt_ok() {  # $1 = run receipt, $2 = freeze receipt, $3... = expected products (exact set)
  .venv/bin/python - "$@" <<'PY'
import hashlib, json, sys
from pathlib import Path
r, fz, want = Path(sys.argv[1]), Path(sys.argv[2]), set(sys.argv[3:])
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rec = json.loads(r.read_text())
ok = (set(rec["products"]) == want and rec.get("freeze_receipt_sha256") == h(fz)
      and all(h(r.parent / p) == v for p, v in rec["products"].items()))
sys.exit(0 if ok else 1)
PY
}

accepted() {  # $1 = Codex answer, $2 = recount JSON, $3 = marker
  [ -f "$3" ] && [ -s "$1" ] && [ -s "$2" ] && [ "$1" -nt "$3" ] && [ "$2" -nt "$3" ] || return 1
  grep -v '^[[:space:]]*$' "$1" | head -1 | grep -q -E '^[[:space:]]*(\*\*)?ACCETTO' || return 1
  grep -q -E 'MODIFICO|RESPINGO' "$1" && return 1
  .venv/bin/python -c 'import json,sys; json.load(open(sys.argv[1]))' "$2" 2>/dev/null
}

prop() { timeout 10 systemctl --user show -p "$1" --value bl-eq8-h6-ssn.service 2>/dev/null; }

say "catena avviata"
start=$(date +%s)
while :; do
  [ $(( $(date +%s) - start )) -gt 43200 ] && stop "H6 SSN non finito entro 12 ore"
  load=$(prop LoadState) || stop "systemctl non risponde (LoadState)"
  st=$(prop ActiveState) || stop "systemctl non risponde (ActiveState)"
  # a transient unit that ends with success is unloaded (not-found); a failed one stays loaded as failed
  [ "$load" = "not-found" ] && break
  [ "$st" = "failed" ] && stop "unità H6 SSN fallita"
  [ "$st" = "inactive" ] && break
  sleep 60
done
if [ "$load" = "loaded" ]; then
  res=$(prop Result) || stop "systemctl non risponde (Result)"
  [ "$res" = "success" ] || stop "unità H6 SSN non riuscita ($res)"
fi
tail -1 reviews/EQ8_H6_SSN_RUN.log | grep -q "^EXIT 0$" || stop "log H6 SSN senza EXIT 0"
receipt_ok results/EQ8_HMI/H6_SSN/RUN_RECEIPT_H6.json results/EQ8_HMI/H6_SSN/FREEZE_H6_SSN.json \
  REPLICATES_H6.jsonl THRESHOLDS_H6.json SUMMARY_H6.json || stop "ricevuta di corsa H6 SSN assente, incompleta o con impronte diverse"
say "H6 SSN finito e verificato"

touch $D/.t_h6 || stop "marcatore H6 non creato"
sleep 1
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_H6_SSN.txt - \
  < reviews/NOTE_CODEX/EQ8_H6_SSN_RICONTEGGIO_20261217_PER_CODEX.txt > $D/codex_h6_ssn.log 2>&1 || stop "codex H6 SSN: errore"
accepted $D/RISPOSTA_CODEX_H6_SSN.txt $D/RICONTEGGIO_CODEX_H6_SSN.json $D/.t_h6 || stop "riconteggio H6 SSN senza ACCETTO esplicito o senza JSON nuovo e valido"
say "riconteggio Codex H6 SSN: ACCETTO"

[ -f results/EQ8_A_BAYES/ARISE/FREEZE_A.json ] || stop "A arise non congelato"
.venv/bin/python -u scripts/eq8_a_bayes.py run --stage arise --procs 14 > reviews/EQ8_A_ARISE_RUN.log 2>&1 \
  || stop "A arise: errore della corsa"
receipt_ok results/EQ8_A_BAYES/ARISE/RUN_RECEIPT_A.json results/EQ8_A_BAYES/ARISE/FREEZE_A.json \
  CALIBRATION_ROWS_A.jsonl CALIBRATION_A.json SUMMARY_A.json || stop "ricevuta di corsa A arise assente, incompleta o con impronte diverse"
say "A arise finito e verificato"

touch $D/.t_a || stop "marcatore A non creato"
sleep 1
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_A_ARISE.txt - \
  < reviews/NOTE_CODEX/EQ8_A_ARISE_RICONTEGGIO_20261217_PER_CODEX.txt > $D/codex_a_arise.log 2>&1 || stop "codex A arise: errore"
accepted $D/RISPOSTA_CODEX_A_ARISE.txt $D/RICONTEGGIO_CODEX_A_ARISE.json $D/.t_a || stop "riconteggio A arise senza ACCETTO esplicito o senza JSON nuovo e valido"
say "riconteggio Codex A arise: ACCETTO"

PATHS="results/EQ8_HMI/H6_SSN reviews/EQ8_H6_SSN_RUN.log results/EQ8_A_BAYES/ARISE reviews/EQ8_A_ARISE_RUN.log
  $D/RISPOSTA_CODEX_H6_SSN.txt $D/RICONTEGGIO_CODEX_H6_SSN.json $D/RISPOSTA_CODEX_A_ARISE.txt
  $D/RICONTEGGIO_CODEX_A_ARISE.json $D/codex_h6_ssn.log $D/codex_a_arise.log"
git add $PATHS || stop "git add"
git commit -q -m "Automatic chain of 17 Dec: H6 SSN products with Codex's recount (ACCETTO), step A stage arise run with Codex's recount (ACCETTO); to be read and documented by Claude

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- $PATHS || stop "git commit"
git push -q || stop "git push"
say "commit e push riusciti; catena finita"
