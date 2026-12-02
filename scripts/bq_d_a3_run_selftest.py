"""Small synthetic regressions for A3 archiving, resumption and recount."""

from dataclasses import replace
import json
import math
from pathlib import Path
import tempfile
from unittest.mock import patch

import numpy as np

import bq_d_a3 as a3
import bq_d_a3_recount as recount
import bq_d_a3_run as runner


def test():
    d, tr, va, y = runner.fixture()
    seed = 2026120219
    small = a3.Config(warm=30, keep=48, thin=3, particles=24, checkpoints=(8, 12))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        def run(path, config=small, deadline=math.inf):
            return runner.run_job(root / path, d, tr, va, y, "D3", 0, seed, config, deadline)

        assert run("before_fit", deadline=0.0)["status"] == "deadline_in_fit"
        assert recount.checked(root / "before_fit")["draws"] == 0
        assert run("before_fit")["status"] == "technical_failure"
        assert recount.checked(root / "before_fit")["status"] == "technical_failure"

        # Independent well-mixed training fixture so the real diagnostic gate can open.
        config = replace(small, keep=1200, thin=3, checkpoints=(100, 120))
        rng = np.random.default_rng(seed)
        start = a3.driver.x_start("L2", False)
        shape = (config.chains, config.keep // config.thin)
        psi = start + rng.normal(0.0, 0.1, size=(*shape, len(start)))
        precision = rng.gamma(2.0, 0.5, size=(*shape, int(tr.sum())))
        trained = list(zip(psi, precision))
        calls = []

        def scorers(*args):
            draw_seed, control = args[-3], args[-1]
            calls.append(draw_seed)
            i = (draw_seed - seed - 10) // 2
            main_score = -40.0 + 0.001 * math.cos(i)
            return main_score, main_score + 20.0 if control else None

        def interrupted(*args):
            if len(calls) == 5:
                raise InterruptedError("synthetic stop")
            return scorers(*args)

        with patch.object(a3, "fit_training", return_value=trained), patch.object(a3, "score_draw", side_effect=interrupted):
            try:
                run("resume", config)
            except InterruptedError:
                pass
            else:
                raise AssertionError("Synthetic interruption did not occur")
        resumed = root / "resume"
        assert recount.checked(resumed)["draws"] == 5
        with patch.object(a3, "fit_training", side_effect=AssertionError("training lost")), patch.object(a3, "score_draw", side_effect=scorers):
            result = run("resume", config)
            assert result["status"] == "established"
            assert len(result["draws"]) == 120
            assert calls == [seed + 10 + 2 * i for i in range(120)]
            assert run("resume", config)["status"] == "established"
            assert len(calls) == 120
        checked = recount.checked(resumed)
        assert [x["draws"] for x in checked["checkpoints"]] == [100, 120]
        assert abs(checked["checkpoints"][-1]["score"] + 40.0) < 0.002
        assert checked["checkpoints"][-1]["established"] is True

        path = resumed / "RESULT.json"
        original = path.read_text()
        for field in ("seed", "score", "mcse"):
            altered = json.loads(original)
            if field == "mcse":
                altered["checkpoints"][-1]["mcse"] += 0.1
            else:
                altered["draws"][0][field] += 1
            runner.write_json(path, altered)
            try:
                recount.checked(resumed)
            except ValueError:
                pass
            else:
                raise AssertionError(f"An altered {field} was accepted")
        path.write_text(original)
        try:
            run("resume", replace(config, particles=12))
        except ValueError:
            pass
        else:
            raise AssertionError("A different configuration resumed")
    print("A3: stop prima del fit, diagnostica negativa, ripresa esatta da 5/120 stime, checkpoint e rifiuti verificati")


if __name__ == "__main__":
    test()
