#!/bin/bash
# Uso: bash codex_round.sh NOME  (legge PROMPT_CODEX_NOME.txt, scrive RISPOSTA_CODEX_NOME.txt e codex_exec_nome.log)
# Esce con il codice di uscita di codex exec (non con quello di cat); stampa «exit N».
set -u
D=/home/gianluca/BL_v8_3_stable/reviews/REVISIONE_MUTUA_EQ8_20261216
N="$1"; low=$(echo "$N" | tr 'A-Z' 'a-z')
/home/gianluca/.local/bin/codex exec -C /home/gianluca/BL_v8_3_stable -s read-only -o "$D/RISPOSTA_CODEX_${N}.txt" "$(cat "$D/PROMPT_CODEX_${N}.txt")" > "$D/codex_exec_${low}.log" 2>&1 < /dev/null
rc=$?
echo "exit $rc"; cat "$D/RISPOSTA_CODEX_${N}.txt"
exit $rc
