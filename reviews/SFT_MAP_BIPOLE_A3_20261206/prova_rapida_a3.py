import importlib.util, sys
spec = importlib.util.spec_from_file_location("rc", "/home/gianluca/BL_v8_3_stable/scripts/sft_map_bipole_pilot_recount.py")
rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)
res = []
def ok(n, c, info=""):
    res.append(bool(c)); print(f"[{'OK' if c else 'FALLITO'}] {n} {info}", flush=True)
rc.selftest_a3_receipt(ok)
rc.selftest_a3_blocks(ok)
print(f"quick: {sum(res)}/{len(res)}")
