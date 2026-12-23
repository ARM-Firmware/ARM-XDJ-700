# ARM 3.12 · Verifica della cache dei tag

Eseguire `python -B tagtests/run.py` da `work/phase312`, con Python 3.10 o successivo. Lo script legge le due applicazioni SH4 decompresse in `../phase310/safe/candidate_application.bin` e `qa/arma/candidate_application.bin`. Scrive `qa/tagtest/result.json` solo se tutte le prove riescono. Le mutazioni riguardano esclusivamente copie in memoria.

Le prove eseguono il codice della cache del firmware. Il caricamento dei file, i dati dei tag, le allocazioni e parte dei servizi del sistema sono simulati. Il carico alternato comprende due istanze della cache, una per lettore, con 144 richieste locali e 144 richieste dal secondo lettore per ogni istanza. Lo stesso numero di traccia può essere presente sui due supporti. Le chiamate sono serializzate. I conteggi dei buffer misurano il modello. Nessuna prova misura la memoria effettiva del lettore, la contesa tra task, i tempi di montaggio USB o il traffico di rete.

## Provenienza e licenza

Licenza GNU GPL versione 3, file LICENSE. I sorgenti di riferimento sono quelli di [700EVO XDJ-700-EVO 1.0.2](https://github.com/700EVO/XDJ-700-EVO/tree/27ec8b696c02b479e4b9c54219cf6f7e0ada25eb/Firmware%20Mods/XDJ-700).

- `verify_anlzfix.py` deriva da `XDJ700 Colored Waveforms/src/verify_anlzfix.py`. L’adattamento ARM verifica l’intervallo di memoria riservato al codice della cache e importa direttamente il profilo colour dell’interprete. La suite conserva le 20 mutazioni originali.
- `sh4emu.py` è la copia inalterata di `lib/xdjtools/sh4emu.py`.
- `run.py` esegue il confronto 3.09 e 3.12, la simulazione alternata e il controllo del collegamento tra risultati e applicazione.
