#!/bin/bash
# Chain of 21 Dec: horizon study run (frozen) -> product fingerprints -> Codex independent recount. No commit.
set -u
export PATH=$HOME/.local/bin:$PATH
BL=/home/gianluca/BL_v8_3_stable
cd "$BL" || exit 1
D=reviews/CATENA_20261221
H=results/EQ8_PROSPECTIVE_HMI/HORIZON
LOG=$D/catena.log
say() { echo "$(date -Is) $*" >> "$LOG"; }
stop() { say "FERMA: $*"; exit 1; }
exec 9> "$D/catena.lock"
flock -n 9 || stop "un'altra catena e' in corso"
say "catena orizzonte avviata"
[ -e "$H/SUMMARY_HORIZON.json" ] && stop "riepilogo gia' presente: nessun rilancio"
.venv/bin/python -B scripts/eq8_prospective_horizon.py run --procs 14 > "$D/run.log" 2>&1 || stop "corsa: errore (vedi run.log)"
[ -s "$H/SUMMARY_HORIZON.json" ] || stop "riepilogo assente"
say "corsa finita"
sha256sum "$H/REPLICATES_HORIZON.jsonl" "$H/NOISE_GRID.json" "$H/GRID_CONVERGENCE.json" "$H/LEVERAGE.json" \
  "$H/SUMMARY_HORIZON.json" > "$D/products.sha256" || stop "impronte non calcolate"
rm -f "$D/.t_r"
touch "$D/.t_r" || stop "marcatore del riconteggio non aggiornato"
[ -e "$D/.t_r" ] || stop "marcatore del riconteggio assente"
sleep 1
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o "$D/RISPOSTA_CODEX_ORIZZONTE_RICONTEGGIO.txt" - \
  < reviews/NOTE_CODEX/EQ8_ORIZZONTE_RICONTEGGIO_20261221_PER_CODEX.txt > "$D/codex_riconteggio.log" 2>&1 \
  || stop "codex riconteggio: errore"
sha256sum -c --quiet "$D/products.sha256" || stop "prodotti cambiati durante il riconteggio"
J="$D/RICONTEGGIO_CODEX_ORIZZONTE.json"
T="$D/RISPOSTA_CODEX_ORIZZONTE_RICONTEGGIO.txt"
[ -s "$T" ] && [ "$T" -nt "$D/.t_r" ] || stop "risposta di Codex assente o vecchia"
[ -s "$J" ] && [ "$J" -nt "$D/.t_r" ] || stop "JSON del riconteggio assente o vecchio"
V=$(head -1 "$T" | tr -d '\r')
case "$V" in
  "VERDETTO: ACCETTO") VT=ACCETTO ;;
  "VERDETTO: MODIFICO") VT=MODIFICO ;;
  *) stop "risposta di Codex senza riga di verdetto" ;;
esac
VJ=$(.venv/bin/python -c "
import json, sys
def bad(c):
    raise ValueError(c)
d = json.load(open(sys.argv[1]), parse_constant=bad)
assert isinstance(d, dict) and d.get('tappa') == 'orizzonte' and d.get('verdetto') in ('ACCETTO', 'MODIFICO')
assert isinstance(d.get('confronto'), dict) and d['confronto']
print(d['verdetto'])" "$J") || stop "JSON del riconteggio non valido"
[ "$VT" = "$VJ" ] || stop "verdetti discordi: testo $VT, JSON $VJ"
say "riconteggio Codex: $VT (testo e JSON concordi)"
say "catena finita; documentazione e commit a Claude"
