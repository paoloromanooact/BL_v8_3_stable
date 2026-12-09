#!/bin/bash
# Morning check of the SFT verification run WITHOUT opening any result: only the progress log, the unit/launcher log, file
# names under PAIRS/ and the 'status'/'pairs_done' fields of META.json. Never reads MAIN.csv, CONVERGENCE.csv or pair JSON contents.
BL=/home/gianluca/BL_v8_3_stable; RUN=$BL/reviews/SFT_VERIFY_RUN_20261207
echo "== unit: $(systemctl --user is-active bl-sft-verify-nightly.service 2>/dev/null) / timer: $(systemctl --user is-active bl-sft-verify-nightly.timer 2>/dev/null)"
echo "== isolated pair 4920: unit $(systemctl --user is-active bl-sft-verify-isolata.service 2>/dev/null) / timer $(systemctl --user is-active bl-sft-verify-isolata.timer 2>/dev/null)"
echo "== launcher log (last lines):"; tail -4 $BL/reviews/SFT_VERIFY_RUN_20261207.log 2>/dev/null | grep -v -E "Average|Page|Socket|Signals|Swaps|File system|context switches|faults"
if [ -f $RUN/progress.log ]; then
  echo "== progress events:"; grep -oE "^[0-9T:-]+ [a-z_]+" $RUN/progress.log | awk '{print $2}' | sort | uniq -c
  echo "== done pairs: $(grep -c ' done ' $RUN/progress.log)/48"
  echo "== skip_memory (pairs never started for memory):"; grep skip_memory $RUN/progress.log | tail -5
  echo "== peak rss of done pairs (MB): $(grep ' done ' $RUN/progress.log | grep -oE 'rss [0-9]+' | awk '{print $2}' | sort -n | tail -1)"
  echo "== last events:"; tail -3 $RUN/progress.log
fi
echo "== pair files saved: $(ls $RUN/PAIRS 2>/dev/null | wc -l)"
[ -f $RUN/META.json ] && python3 -c "import json;m=json.load(open('$RUN/META.json'));print('== META status:',m.get('status'),'pairs_done:',m.get('pairs_done'),'set:',m.get('set'))"
echo "== oomd/killed since yesterday: $(journalctl --user --since yesterday 2>/dev/null | grep -ciE 'oomd|Killed process')"
echo "== BT (automatic after completion): $(grep -E '^=== BT (start|end)|refused' $BL/reviews/BT_HMI_RUN.log 2>/dev/null | tail -2 | tr '\n' ' ')"
