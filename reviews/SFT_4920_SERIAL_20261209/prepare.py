from pathlib import Path
import difflib

root = Path('/home/gianluca/BL_v8_3_stable')
out = Path(__file__).parent
p = root / 'scripts/sft_observed_dev_run.py'
original = p.read_text()
text = original

def replace(old, new):
    global text
    assert text.count(old) == 1, old
    text = text.replace(old, new)

replace('    Bn = narrow.evolve(B0, gap_s)\n', '''    # The wide solution is needed below, but its sparse factors are no longer used.
    del wide._ops
    Bn = narrow.evolve(B0, gap_s)
    del narrow._ops
''')
replace('''        models = {"persistence": B0, "rotation": rot_box.evolve(B0, gap_s)}
        for tn, par in transports.items():
            bx = L.LocalBox(lat_rng, lon_rng, P.STEP, **par)
            models[tn] = bx.evolve(B0, gap_s)
''', '''        def model_fields():
            yield "persistence", B0
            yield "rotation", rot_box.evolve(B0, gap_s)
            rot_box._ops.clear()
            for name, par in transports.items():
                box = L.LocalBox(lat_rng, lon_rng, P.STEP, **par)
                field = box.evolve(B0, gap_s)
                del box
                yield name, field
                del field

''')
replace('        for name, B in models.items():\n','        for name, B in model_fields():\n')
replace('''        if kind == "raw":
            bsel = P.measure.base_mask''','''            del B, x, y, w
        if kind == "raw":
            bsel = P.measure.base_mask''')
# Clear factor caches without deleting attributes of objects still used for geometry below.
text = text.replace('del wide._ops', 'wide._ops.clear()').replace('del narrow._ops', 'narrow._ops.clear()')
(out / p.name).write_text(text)
(out / '4920_serial.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True), text.splitlines(True), fromfile='a/scripts/' + p.name, tofile='b/scripts/' + p.name)))
