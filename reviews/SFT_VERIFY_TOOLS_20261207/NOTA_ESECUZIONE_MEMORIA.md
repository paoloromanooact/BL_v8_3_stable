# Verifica SFT — configurazione effettiva della memoria (nota di esecuzione, 7 dicembre 2026)

Correzione di Codex alla voce 16 del registro congelato (il testo del registro non cambia): `--mem-gb 14` non è un tetto per
processo ma un **budget complessivo sulla memoria stimata dei job simultanei** (`sft_observed_dev_run.run`: una coppia parte
solo se la somma dei picchi stimati delle coppie in corso più la sua sta nel budget; una coppia stimata oltre il budget non
parte nemmeno da sola, `skip_memory`). Configurazione effettiva della corsa del 7/12: `--workers 2 --mem-gb 14`, unità systemd
con MemoryMax 30 GiB. È più prudente di quanto scritto (due coppie insieme solo se la somma stimata è ≤ 14 GiB): la corsa può
allungarsi. Rischio da controllare ogni mattina nel log: righe `skip_memory` (coppia stimata oltre 14 GiB, massimo dello
sviluppo 12,4 GiB). Se compaiono, la notte successiva si alza il budget con una nota motivata dalla sola stima di memoria.
