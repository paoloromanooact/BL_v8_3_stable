#!/bin/bash
# S-ID warm-up comparison (Codex, 30 Nov 2026), PREPARED, NOT STARTED: G2 (Joy varying in time, no quenching), model
# MQ_v_hn20 (the case whose tail ESS of log_sigma_v stayed below 400 at 1000 draws), 4 chains, 1500 saved draws,
# warm-up 300 against 1000; checkpoints 500 / 1000 / 1500; R-hat, ESS bulk/tail, P(beta<0) and log BF_0Q compared.
# Seeds (docs/SEED_REGISTRY.md): response 36_405_099 = the response of the 27 Nov short G2 trial (intentional reuse:
# same data); chains 36_412_000 + c, the SAME for both warm-ups (intentional reuse: paired comparison).
# Slice S-ID: 8 single-thread processes (two variants x 4 chains), ONLY when no SMC run is active (shared rule).
#   bash reviews/BQ_SID_WARMUP_20261130/run.sh [--smoke]
set -euo pipefail
D=/home/gianluca/BL_v8_3_stable/reviews/BQ_SID_WARMUP_20261130
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if pgrep -f "scripts/bq_cv_psi_smc.py" >/dev/null; then echo "refused: an SMC run is active"; exit 1; fi
if [[ "${1:-}" == "--smoke" ]]; then OUT=$D/SMOKE; WARMS="5 10"; KEEP=20; CPS="10,20"; else OUT=$D; WARMS="300 1000"; KEEP=1500; CPS="500,1000,1500"; fi
date -Is | tee -a $D/run.log
git rev-parse HEAD | tee -a $D/run.log
for W in $WARMS; do
  [[ -e "$OUT/warm$W" ]] && { echo "refused: $OUT/warm$W exists"; exit 1; }
  timeout 90m .venv/bin/python -u -c "
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path('scripts').resolve()))
import bq_sizing_pilot as p
p.CHECKPOINTS = tuple(int(x) for x in '$CPS'.split(','))
p.FITS = (p.FITS[1],)                                   # MQ_v_hn20 only (f = 0 after the reduction)
p.SEED0 = 36_411_000                                    # chain seed = SEED0 + 1000*g(=1) + c = 36_412_000 + c
p.response = lambda D, g, r: p.IP.simulate(D, p.GENS[g], np.random.default_rng(36_405_099))
p.main()
" --out "$OUT/warm$W" --reps 1 --gens 1 --warm $W --keep $KEEP --procs 4 > "$OUT.warm$W.log" 2>&1 &
done
wait
date -Is | tee -a $D/run.log
