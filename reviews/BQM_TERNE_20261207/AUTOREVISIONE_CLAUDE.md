# Autorevisione tecnica di Claude prima del congelamento del protocollo BQ-M terne (7 dicembre 2026)

1. Campione: le 13 terne con arco MDI–HMI certificato; la selezione rifà il controllo contro la lista del testo e si ferma
   se diversa (verificato: 13, le 6 escluse con motivo «no_audit_arc»). Colonne di PAIRS.csv identiche al secondo campione,
   così disponibilità, scaricamento e confronto si usano senza modifiche; pair_sha256 con prefisso proprio (BQM_TRIPLES_V1).
2. Identità: NOAA 11068 è nel secondo campione (slot 12): riscaricarla dà un controllo esterno di tutta la catena.
3. Limiti di trasporto proporzionati (13 coppie contro 20: tetto 300 richieste contro 450).
4. MWO: misura invariata del pilota; la regola sul centro della finestra (DPD se presente, altrimenti centro HMI) è scritta
   prima; il criterio di bilanciamento è solo sensibilità, perché pensato dopo 11068 (dichiarato).
5. Limite scientifico dichiarato: maggio–ottobre 2010, 12 su 13 al centro del disco, regioni poco intense; il ponte non si
   estende da solo a regioni intense o ad altre fasi del ciclo (osservazione di Gianluca del 7/12).
6. Da verificare dopo lo scaricamento, prima di leggere i tilt nuovi: controllo di identità di 11068.
