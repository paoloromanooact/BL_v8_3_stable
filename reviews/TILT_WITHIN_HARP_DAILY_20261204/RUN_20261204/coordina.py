"""Start the authorised local tilt analysis only after a complete download."""
import argparse
from datetime import datetime
import fcntl
import json
from pathlib import Path
import re
import time

import pandas as pd

import tilt_within_harp_local as analysis


LOCAL = Path(__file__).resolve().parent
DOWNLOAD_LOG = analysis.DIR / "download_night.log"
UPSTREAM_RECEIPT = analysis.ROOT / "docs/PROTOCOL_TILT_WITHIN_HARP_FREEZE.json"


def preflight():
    paths = dict(runner=Path(analysis.__file__), protocol=analysis.PROTOCOL,
                 seed_registry=LOCAL / "SEMI.txt", selection=analysis.SEL)
    expected = json.loads((LOCAL / "PREPARAZIONE.json").read_text())
    if {key: analysis.sha(path) for key, path in paths.items()} != expected:
        raise SystemExit("Arresto: codice, protocollo, semi o selezione modificati dopo la preparazione")
    selected = pd.read_csv(analysis.SEL, usecols=["HARPNUM", "T_REC"])
    if len(selected) != 17976 or selected.duplicated().any():
        raise SystemExit("Arresto: numerosità o chiavi della selezione inattese")
    return selected


def wait_download(n):
    pattern = re.compile(r"END: complete (\d+)/(\d+), missing (\d+)")
    while True:
        lines = DOWNLOAD_LOG.read_text().splitlines()
        last = next((pattern.search(s) for s in reversed(lines) if "END: complete " in s), None)
        if last is not None:
            complete, total, missing = map(int, last.groups())
            if total != n or complete + missing != n or complete <= 0:
                raise SystemExit("Arresto: conteggio finale dello scaricamento incoerente con la selezione")
            return complete, missing
        time.sleep(45)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    selected = preflight()
    if args.check:
        print(f"Preflight OK: {len(selected)} chiavi uniche e impronte locali coerenti")
        return
    with (LOCAL / "supervisor.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for path in (analysis.FREEZE, analysis.EPOCHS, UPSTREAM_RECEIPT):
            if path.exists():
                raise SystemExit(f"Arresto per evitare una corsa duplicata: {path}")
        print(f"{datetime.now().astimezone().isoformat()} attesa del download completo", flush=True)
        complete, missing = wait_download(len(selected))
        if UPSTREAM_RECEIPT.exists():
            raise SystemExit("Arresto: compare una ricevuta BL, controllare che non esista già un avvio")
        preflight()
        analysis.build_files_manifest()
        maps = pd.read_csv(analysis.FILES_MANIFEST, usecols=["HARPNUM", "T_REC"])
        absent = pd.MultiIndex.from_frame(selected).difference(pd.MultiIndex.from_frame(maps))
        foreign = pd.MultiIndex.from_frame(maps).difference(pd.MultiIndex.from_frame(selected))
        if (len(maps) != complete or len(absent) != missing or len(foreign) or maps.duplicated().any()):
            raise SystemExit("Arresto: manifest incoerente con selezione e disponibilità dichiarata dal download")
        if missing:
            absent.to_frame(index=False).to_csv(LOCAL / "EPOCHE_MANCANTI.csv", index=False)
        analysis.write_receipt("ok procedi", None,
            "Non cieco a BQ-D, R1-R5, A3 e ai conteggi dei metadati. Nessun tilt giornaliero letto prima della ricevuta.",
            "Codex: 26/26 sulla versione locale, quinto giro confermato, confronto QR su 13 generatori e 1040 sorteggi.")
        print(f"{datetime.now().astimezone().isoformat()} ricevuta locale SHA-256 {analysis.sha(analysis.FREEZE)}", flush=True)
        analysis.measure_all(1)
        analysis.run(1)
        print(f"{datetime.now().astimezone().isoformat()} completato", flush=True)


if __name__ == "__main__":
    main()
