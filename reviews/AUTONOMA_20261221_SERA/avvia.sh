#!/bin/bash
cd /home/gianluca/BL_v8_3_stable
exec claude -p "Esegui il compito descritto in reviews/AUTONOMA_20261221_SERA/COMPITO.md (leggilo tutto prima di iniziare): chiusura di S2, poi D con la chiusura letterale delle eq. (1)–(2), SEMPRE in revisione mutua con Codex. Sei una sessione autonoma: nessuno risponde a domande; documenta tutto in STATO.md." \
  --model claude-opus-5-5 \
  --allowedTools "Bash" "Edit" "Write" "Read" "Glob" "Grep" \
  --disallowedTools "Bash(git push --force*)" "Bash(git push -f*)" "Bash(git reset --hard*)" "Bash(rm -rf /*)" "Bash(git clean*)" "Bash(git add -A*)" \
  --add-dir /storage/shared/gianluca /tmp /home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots \
  --output-format stream-json --verbose
