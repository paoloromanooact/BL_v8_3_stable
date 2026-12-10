# Addendum al registro dei semi — B1, attribuzione del campo polare Nord (10 dicembre 2026)

- `scripts/b1_polar_attribution.py --run`: bootstrap stratificato delle regioni dentro ogni classe, 2.000 repliche, un solo
  flusso `default_rng(36_975_000)`. Zona riservata 36_975_000–36_975_999 (libera al 9/12: nessun intervallo registrato fra
  36_960_000 e 37_019_999). Il selftest usa `default_rng(5)` su dati sintetici.
