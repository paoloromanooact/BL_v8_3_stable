import importlib.util
import json
from pathlib import Path
import sys
import tempfile

root = Path('/home/gianluca/BL_v8_3_stable')
sys.path[:0] = [str(root / 'scripts'), str(root / 'python')]
import sft_observed_dev_run as original

spec = importlib.util.spec_from_file_location('serial', Path(__file__).with_name('sft_observed_dev_run.py'))
serial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(serial)

with tempfile.TemporaryDirectory() as work:
    rows = original.synthetic_short(work)
    for row in rows.to_dict('records'):
        outputs = []
        for variant in (original, serial):
            outputs.append(json.dumps(variant.pair_main(row, variant.cached_reader(Path(work) / 'fits'), variant.P.TRANSPORTS, variant.KINDS), sort_keys=True))
        if outputs[0] != outputs[1]:
            raise AssertionError(f'Numeric or status difference on synthetic HARP {row["HARPNUM"]}')
        records = json.loads(outputs[0])
        assert len(records) == 3 and all(r['status'] == 'ok' and r['boundary_status'] == 'ok' for r in records)
        print(f'HARP {row["HARPNUM"]}: identical JSON across 3 field types, {sum(map(len, records))} fields, including boundary checks', flush=True)
