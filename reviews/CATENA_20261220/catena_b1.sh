#!/bin/bash
# Automatic chain of 20 Dec 2026 for step B1 (programme §§ 16-17; permanent go after Codex's ACCETTO; Gianluca:
# "sempre revisionati mutuamente con codex"). Built on the chain of 17 Dec (rev. 8, Codex ACCETTO): same helpers, same
# stop rules. Steps, each checking the previous one:
# 1) power unit bl-eq8-b1-potenza finished with EXIT 0 and every expected replicate present (24 319 seeds, no duplicates);
# 2) summaries C2 and R1 (scripts/eq8_b1_mwo.py summary);
# 3) Codex recount of the summaries: explicit "VERDETTO: ACCETTO" and a fresh valid JSON with tappa "B1 riepilogo";
# 4) only if the C2 summary gives fit_access = true: the single observed fit (fit), then Codex recount of the fit with
#    tappa "B1 fit"; otherwise the chain records "fit non ammesso" and goes to publication;
# 5) commit limited to the authorised paths, push; catena.log not committed.
# rev. 2 after Codex's MODIFICO: stop on an unreadable or malformed fit_access (fit skipped only on an explicit false);
# fit receipt checked against the freeze receipt, FIT_B1.json and the two recounted summaries; products listed
# explicitly, fit files added only after the ACCETTO of their recount; pre-existing fit files stop the chain.
# rev. 3 after Codex's second MODIFICO: exit 0 -> fit, 1 -> skip, anything else -> stop (duplicate keys and NaN refused);
# pre-existing fit products checked at start; summary SHA-256 fixed right after the summary, checked before the fit,
# against the fit receipt and again before publication; every listed path checked before the commit.
# rev. 4 after Codex's third MODIFICO: explicit parser token for the fit decision, overflow refused; the original
# summary, manifest and fit fingerprints are kept in memory and every later check compares against them.
# rev. 5 after Codex's fourth MODIFICO: fit fingerprints fixed before the receipt check, which uses the same contents.
# rev. 6 after Codex's fifth MODIFICO: the fit receipt is read once and parsed from the fingerprinted bytes.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
D=reviews/CATENA_20261220; LOG=$D/catena.log
exec 9>"$D/catena.lock" || { echo "lock non creato" >&2; exit 1; }
flock -n 9 || { echo "$(date -Is) un'altra istanza della catena è attiva: uscita" >&2; exit 1; }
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

accepted() {  # $1 = Codex answer, $2 = recount JSON, $3 = marker, $4 = expected "tappa"
  # first non-empty line exactly "VERDETTO: ACCETTO"; no MODIFICO/RESPINGO anywhere; JSON object (no NaN/Infinity) with
  # tappa = $4, verdetto = "ACCETTO" and a non-empty object "confronto"
  [ -f "$3" ] && [ -s "$1" ] && [ -s "$2" ] && [ "$1" -nt "$3" ] && [ "$2" -nt "$3" ] || return 1
  # first physical line read in binary mode, compared byte by byte after removing only the final LF (NUL, CR, spaces fail)
  .venv/bin/python -c 'import sys; sys.exit(0 if open(sys.argv[1], "rb").read().split(b"\n", 1)[0] == b"VERDETTO: ACCETTO" else 1)' "$1" || return 1
  grep -q -E 'MODIFICO|RESPINGO' "$1" && return 1
  .venv/bin/python - "$2" "$4" <<'PY' 2>/dev/null
import json, math, sys
def bad(c): raise ValueError(c)
def num(t):
    v = float(t)
    if not math.isfinite(v):
        raise ValueError(t)
    return v
d = json.load(open(sys.argv[1]), parse_constant=bad, parse_float=num)
ok = (isinstance(d, dict) and d.get("tappa") == sys.argv[2] and d.get("verdetto") == "ACCETTO"
      and isinstance(d.get("confronto"), dict) and len(d["confronto"]) > 0)
sys.exit(0 if ok else 1)
PY
}

unit() {
  local out
  out=$(timeout 10 systemctl --user show -p LoadState -p ActiveState -p Result bl-eq8-b1-potenza.service 2>/dev/null) || return 1
  load=$(sed -n 's/^LoadState=//p' <<< "$out"); st=$(sed -n 's/^ActiveState=//p' <<< "$out"); res=$(sed -n 's/^Result=//p' <<< "$out")
  [ -n "$load" ] && [ -n "$st" ]
}

same() {  # file, expected sha256 held in memory
  [ -n "$2" ] && [ "$(sha256sum < "$1" | cut -d' ' -f1)" = "$2" ]
}
sums_intact() {
  same results/EQ8_B1_MWO/SUMMARY_B1_C2.json "$H_C2" && same results/EQ8_B1_MWO/SUMMARY_B1_R1.json "$H_R1" \
    && same $D/summaries.sha256 "$H_MAN"
}
say "catena B1 avviata"
for f in FIT_B1.json FIT_RECEIPT_B1.json FIT_STARTED; do
  [ -e results/EQ8_B1_MWO/$f ] && stop "prodotto del fit già presente all'avvio della catena: $f"
done
start=$(date +%s)
while :; do
  [ $(( $(date +%s) - start )) -ge 86400 ] && stop "potenza B1 non finita entro 24 ore"
  unit || stop "systemctl non risponde"
  [ "$load" = "not-found" ] && break
  [ "$st" = "failed" ] && stop "unità potenza B1 fallita"
  [ "$st" = "inactive" ] && break
  sleep 120
done
[ $(( $(date +%s) - start )) -ge 86400 ] && stop "potenza B1 non finita entro 24 ore"
if [ "$load" = "loaded" ]; then [ "$res" = "success" ] || stop "unità potenza B1 non riuscita ($res)"; fi
tail -1 reviews/EQ8_B1_POWER_RUN.log | grep -q "^EXIT 0$" || stop "log potenza B1 senza EXIT 0"
.venv/bin/python - <<'PY' || stop "repliche B1 incomplete o duplicate"
import json, sys
sys.path.insert(0, "scripts")
import eq8_b1_mwo as B
want = {t["seed"] for t in B.tasks()}
got = [json.loads(l)["seed"] for l in open("results/EQ8_B1_MWO/REPLICATES_B1.jsonl")]
sys.exit(0 if set(got) == want and len(got) == len(want) else 1)
PY
say "potenza B1 finita e completa"

.venv/bin/python scripts/eq8_b1_mwo.py summary > $D/summary.log 2>&1 || stop "riepilogo B1 non riuscito"
[ -s results/EQ8_B1_MWO/SUMMARY_B1_C2.json ] && [ -s results/EQ8_B1_MWO/SUMMARY_B1_R1.json ] || stop "riepiloghi B1 assenti"
sha256sum results/EQ8_B1_MWO/SUMMARY_B1_C2.json results/EQ8_B1_MWO/SUMMARY_B1_R1.json > $D/summaries.sha256 \
  || stop "impronte dei riepiloghi non scritte"
H_C2=$(sha256sum < results/EQ8_B1_MWO/SUMMARY_B1_C2.json | cut -d' ' -f1)
H_R1=$(sha256sum < results/EQ8_B1_MWO/SUMMARY_B1_R1.json | cut -d' ' -f1)
H_MAN=$(sha256sum < $D/summaries.sha256 | cut -d' ' -f1)
[ ${#H_C2} -eq 64 ] && [ ${#H_R1} -eq 64 ] && [ ${#H_MAN} -eq 64 ] || stop "impronte originali non calcolate"
say "riepiloghi B1 scritti e impronte fissate"

touch $D/.t_s || stop "marcatore riepilogo non creato"
sleep 1
codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_B1_RIEPILOGO.txt - \
  < reviews/NOTE_CODEX/EQ8_B1_RIEPILOGO_RICONTEGGIO_20261220_PER_CODEX.txt > $D/codex_riepilogo.log 2>&1 || stop "codex riepilogo: errore"
accepted $D/RISPOSTA_CODEX_B1_RIEPILOGO.txt $D/RICONTEGGIO_CODEX_B1_RIEPILOGO.json $D/.t_s "B1 riepilogo" || stop "riconteggio riepilogo senza ACCETTO esplicito o senza JSON nuovo e valido"
say "riconteggio Codex riepilogo B1: ACCETTO"

FITPATHS=""
sums_intact || stop "riepiloghi o manifesto cambiati dopo il riconteggio"
FA=$(.venv/bin/python -c '
import json, math, sys
def pairs(kv):
    keys = [k for k, _ in kv]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key")
    return dict(kv)
def bad(c):
    raise ValueError(c)
def flt(t):
    x = float(t)
    if not math.isfinite(x):
        raise ValueError(t)
    return x
try:
    v = json.load(open("results/EQ8_B1_MWO/SUMMARY_B1_C2.json"), object_pairs_hook=pairs, parse_constant=bad,
                  parse_float=flt)["fit_access"]
except Exception:
    sys.exit(2)
print("FIT_SI" if v is True else "FIT_NO" if v is False else "FIT_MALFORMATO")') || stop "lettura di fit_access non riuscita"
[ "$FA" = "FIT_SI" ] || [ "$FA" = "FIT_NO" ] || stop "fit_access assente, duplicato o malformato nel riepilogo C2 ($FA)"
if [ "$FA" = "FIT_SI" ]; then
  .venv/bin/python -u scripts/eq8_b1_mwo.py fit > reviews/EQ8_B1_FIT_RUN.log 2>&1 || stop "fit B1 non riuscito"
  [ -s results/EQ8_B1_MWO/FIT_B1.json ] && [ -s results/EQ8_B1_MWO/FIT_RECEIPT_B1.json ] && [ -s results/EQ8_B1_MWO/FIT_STARTED ] \
    || stop "prodotti del fit B1 assenti"
  # fingerprints fixed first: the receipt check and the recount both work on these exact contents
  H_FIT=$(sha256sum < results/EQ8_B1_MWO/FIT_B1.json | cut -d' ' -f1)
  H_REC=$(sha256sum < results/EQ8_B1_MWO/FIT_RECEIPT_B1.json | cut -d' ' -f1)
  H_STA=$(sha256sum < results/EQ8_B1_MWO/FIT_STARTED | cut -d' ' -f1)
  [ ${#H_FIT} -eq 64 ] && [ ${#H_REC} -eq 64 ] && [ ${#H_STA} -eq 64 ] || stop "impronte del fit non calcolate"
  sums_intact || stop "riepiloghi o manifesto cambiati prima del confronto con la ricevuta del fit"
  .venv/bin/python - "$H_C2" "$H_R1" "$H_FIT" "$H_REC" <<'PY' || stop "ricevuta del fit non coerente con congelamento, riepiloghi o FIT_B1.json"
import hashlib, json, sys
from pathlib import Path
o = Path("results/EQ8_B1_MWO")
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
raw = (o / "FIT_RECEIPT_B1.json").read_bytes()  # read once: the parsed receipt is exactly the fingerprinted bytes
if hashlib.sha256(raw).hexdigest() != sys.argv[4]:
    sys.exit(1)
fit_raw = (o / "FIT_B1.json").read_bytes()
r = json.loads(raw)
ok = (r.get("freeze_receipt_sha256") == h(o / "FREEZE_B1.json")
      and r.get("summaries") == {lv: h(o / f"SUMMARY_B1_{lv}.json") for lv in ("C2", "R1")}
      and r.get("summaries") == {Path(p).name.split("_")[-1].split(".")[0]: d
                                 for d, p in (l.split() for l in open("reviews/CATENA_20261220/summaries.sha256"))}
      and r.get("summaries") == {"C2": sys.argv[1], "R1": sys.argv[2]}
      and hashlib.sha256(fit_raw).hexdigest() == sys.argv[3]
      and r.get("products") == {"FIT_B1.json": sys.argv[3]})
sys.exit(0 if ok else 1)
PY
  same results/EQ8_B1_MWO/FIT_STARTED "$H_STA" || stop "FIT_STARTED cambiato durante la verifica della ricevuta"
  say "fit B1 eseguito e ricevuta verificata"
  touch $D/.t_f || stop "marcatore fit non creato"
  sleep 1
  codex exec -s workspace-write -C "$BL" --skip-git-repo-check -o $D/RISPOSTA_CODEX_B1_FIT.txt - \
    < reviews/NOTE_CODEX/EQ8_B1_FIT_RICONTEGGIO_20261220_PER_CODEX.txt > $D/codex_fit.log 2>&1 || stop "codex fit: errore"
  accepted $D/RISPOSTA_CODEX_B1_FIT.txt $D/RICONTEGGIO_CODEX_B1_FIT.json $D/.t_f "B1 fit" || stop "riconteggio fit senza ACCETTO esplicito o senza JSON nuovo e valido"
  say "riconteggio Codex fit B1: ACCETTO"
  FITPATHS="results/EQ8_B1_MWO/FIT_B1.json results/EQ8_B1_MWO/FIT_RECEIPT_B1.json results/EQ8_B1_MWO/FIT_STARTED
    reviews/EQ8_B1_FIT_RUN.log $D/RISPOSTA_CODEX_B1_FIT.txt $D/RICONTEGGIO_CODEX_B1_FIT.json $D/codex_fit.log"
else
  say "fit B1 non ammesso: né O1 né O2 superati (programma § 16)"
fi

# the replicates (tens of MB) are published compressed; the uncompressed file stays local (git-ignored)
gzip -k -n -f results/EQ8_B1_MWO/REPLICATES_B1.jsonl || stop "compressione delle repliche non riuscita"
B1FILES="results/EQ8_B1_MWO/FREEZE_B1.json results/EQ8_B1_MWO/GENERATOR_B1.npz results/EQ8_B1_MWO/SUMMARY_B1_C2.json
  results/EQ8_B1_MWO/SUMMARY_B1_R1.json results/EQ8_B1_MWO/REPLICATES_B1.jsonl.gz"
sums_intact || stop "riepiloghi o manifesto cambiati prima della pubblicazione"
if [ "$FA" = "FIT_SI" ]; then
  same results/EQ8_B1_MWO/FIT_B1.json "$H_FIT" && same results/EQ8_B1_MWO/FIT_RECEIPT_B1.json "$H_REC" \
    && same results/EQ8_B1_MWO/FIT_STARTED "$H_STA" || stop "prodotti del fit cambiati durante il riconteggio"
fi
PATHS="$B1FILES reviews/EQ8_B1_POWER_RUN.log $D/summary.log $D/RISPOSTA_CODEX_B1_RIEPILOGO.txt
  $D/RICONTEGGIO_CODEX_B1_RIEPILOGO.json $D/codex_riepilogo.log $D/summaries.sha256 $FITPATHS"
for f in $PATHS; do [ -s "$f" ] || stop "percorso da pubblicare assente o vuoto: $f"; done
git add $PATHS || stop "git add"
git commit -q -m "Automatic chain of 20 Dec: B1 power study (24 319 replicates), summaries with Codex's recount (ACCETTO), observed fit if admitted with Codex's recount; to be read and documented by Claude

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- $PATHS || stop "git commit"
git push -q || stop "git push"
say "commit e push riusciti; catena B1 finita"
