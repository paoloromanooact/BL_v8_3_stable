#!/bin/bash
cd /home/gianluca/BL_v8_3_stable
exec claude -p "Esegui il compito descritto (TUTTO il programma degli H, in revisione mutua con Codex) in reviews/AUTONOMA_20261216/COMPITO.md (leggilo tutto prima di iniziare). Sei una sessione autonoma: nessuno risponde a domande; decidi con Codex secondo le regole del file e documenta tutto in STATO.md." \
  --model claude-opus-5-5 \
  --allowedTools "Bash" "Edit" "Write" "Read" "Glob" "Grep" \
  --disallowedTools "Bash(git push --force*)" "Bash(git push -f*)" "Bash(git reset --hard*)" "Bash(rm -rf /*)" "Bash(git clean*)" \
  --add-dir /storage/shared/gianluca /tmp \
  --output-format stream-json --verbose
