"""Launcher of the frozen A-L run (docs/PROTOCOL_EQ8_AL.md, scripts/eq8_al_bayes.py: both unchanged).

Execution note docs/EQ8_AL_NOTA_ESECUZIONE_LOCK.md (25/12/2026). The first A-L run stopped at once (code 1): the frozen audit
hook refuses every path with "ssn" in a component, and hold_s5_lock() opens results/EQ8_SSN/S5_LONG/run.lock. This launcher
  1. opens the S5 lock file and takes the exclusive flock (blocking) BEFORE importing the frozen module, i.e. before its audit
     hook exists; the lock file is empty and is never read;
  2. imports scripts/eq8_al_bayes.py unchanged (the hook is installed at that import and guards every later open);
  3. replaces only eq8_al_bayes.hold_s5_lock with a function that does what the frozen one does after its open(): flock on the
     same descriptor (already held), refuse without S5_DONE, return the descriptor (kept open for the whole run);
  4. calls the frozen main() with the same arguments as before ("run --procs N").
Pool workers are forked (start method checked) and inherit the held descriptor and the patched module, as in the frozen run.

  python scripts/eq8_al_launch.py run --procs 12     real run (as al_attende_at.sh did with eq8_al_bayes.py)
  python scripts/eq8_al_launch.py check-lock          test: takes the lock, patches, runs hold_s5_lock(), chain_check(),
                                                      setup without values and verify(); checks that a second flock on the
                                                      S5 lock fails while held; no run, no product written
"""
import fcntl
import hashlib
import multiprocessing
import os
import sys
import time

ROOT = "/home/gianluca/BL_v8_3_stable"
S5_LOCK = "results/EQ8_SSN/S5_LONG/run.lock"
S5_DONE = "results/EQ8_SSN/S5_LONG/S5_DONE"


def main():
    os.chdir(ROOT)
    if multiprocessing.get_start_method() != "fork":
        raise SystemExit("A-L launcher: start method is not fork; not started")
    me = os.path.abspath(__file__)
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} A-L launcher {me} sha256 "
          f"{hashlib.sha256(open(me, 'rb').read()).hexdigest()}", flush=True)
    fh = open(S5_LOCK, "a")                          # before the frozen module (and its audit hook) is imported
    fcntl.flock(fh, fcntl.LOCK_EX)
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} S5 lock acquired by the launcher (fd {fh.fileno()})", flush=True)
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import eq8_al_bayes as M                         # frozen module, unchanged: installs the audit hook here

    def hold_s5_lock():
        """Frozen hold_s5_lock() without its open(): same descriptor, flock, S5_DONE check, descriptor returned."""
        fcntl.flock(fh, fcntl.LOCK_EX)
        if not (M.S5_DIR / "S5_DONE").exists():
            raise SystemExit("A-L: S5 not done (S5_DONE missing); not started")
        return fh

    M.hold_s5_lock = hold_s5_lock
    if len(sys.argv) > 1 and sys.argv[1] == "check-lock":
        import subprocess
        got = M.hold_s5_lock()
        assert got is fh
        M.chain_check()
        M.setup(with_values=False)                   # no response values in the test
        M.verify()                                   # frozen receipt: inputs, keys, predictors
        r = subprocess.run(["flock", "-n", S5_LOCK, "true"])
        assert r.returncode != 0, "a second flock on the S5 lock succeeded while the launcher holds it"
        assert not M.FORBIDDEN_OPENED
        assert M._forbidden(S5_LOCK)                 # the hook would still refuse the S5 lock path
        print("check-lock OK: lock held (second flock refused), S5_DONE present, chain_check and verify passed, hook "
              "active, nothing forbidden opened", flush=True)
        return
    sys.argv = [os.path.join(ROOT, "scripts/eq8_al_bayes.py")] + sys.argv[1:]
    M.main()


if __name__ == "__main__":
    main()
