#!/bin/bash
D=/home/gianluca/BL_v8_3_stable/reviews/CODEX_REVIEW_20261204_1430
until [ "$(date +%s)" -ge "$(date -d '2026-12-04 14:30' +%s)" ]; do sleep 30; done
cd /home/gianluca/BL_v8_3_stable && ~/.local/bin/codex exec -s read-only -C /home/gianluca/BL_v8_3_stable --skip-git-repo-check -o $D/RISPOSTA.txt - < $D/PROMPT.txt > $D/codex_exec.log 2>&1
echo "exit $?" >> $D/codex_exec.log
