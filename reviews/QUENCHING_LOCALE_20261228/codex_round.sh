#!/bin/bash
# Uso: bash codex_round.sh NOME  (legge PROMPT_CODEX_NOME.txt, scrive RISPOSTA_CODEX_NOME.txt e codex_exec_nome.log)
# Ogni tentativo precedente viene archiviato con data e ora; esce con il codice di codex exec e con 3 se la risposta non è
# stata scritta in questo tentativo. Stampa «exit N».
set -u
D=/home/gianluca/BL_v8_3_stable/reviews/QUENCHING_LOCALE_20261228/codex
N="$1"; low=$(echo "$N" | tr 'A-Z' 'a-z'); ts=$(date +%Y%m%d_%H%M%S)_$$
R="$D/RISPOSTA_CODEX_${N}.txt"; L="$D/codex_exec_${low}.log"
if [ -e "$R" ]; then mv -n "$R" "$D/RISPOSTA_CODEX_${N}_tentativo_$ts.txt" && [ ! -e "$R" ] || { echo "exit 4 (archiviazione della risposta non riuscita)"; exit 4; }; fi
if [ -e "$L" ]; then mv -n "$L" "$D/codex_exec_${low}_tentativo_$ts.log" && [ ! -e "$L" ] || { echo "exit 4 (archiviazione del log non riuscita)"; exit 4; }; fi
start=$(date +%s)
/home/gianluca/.local/bin/codex exec -C /home/gianluca/BL_v8_3_stable -s read-only --skip-git-repo-check -o "$R" "$(cat "$D/PROMPT_CODEX_${N}.txt")" > "$L" 2>&1 < /dev/null
rc=$?
if [ $rc -eq 0 ] && { [ ! -s "$R" ] || [ "$(stat -c %Y "$R")" -lt "$start" ]; }; then rc=3; fi
echo "exit $rc"; [ -e "$R" ] && cat "$R"; grep -iE "out of credits|usage limit|rate.?limit" "$L" | tail -1
exit $rc
