# Rapporto software · ARM XDJ-700 MAIN 3.10 TEST

**Esito limitato al laboratorio.** È stato riprodotto e corretto un difetto nella gestione dei dati di analisi. Il blocco fisico dei due XDJ-700 resta da verificare. Nessun lettore è stato aggiornato durante i controlli.

## Confronto delle due versioni

Il simulatore esegue il codice SH4 della cache. Dati dei file, allocazioni e parte dei servizi di sistema sono simulati. I due lettori sono rappresentati da istanze indipendenti. Per ciascuna istanza sono state alternate 144 richieste locali e 144 remote con la stessa sequenza nelle due versioni. Le chiamate sono serializzate.

| Misura | 3.09 | 3.10 |
|---|---:|---:|
| Letture senza dati su 576 | 90 | 0 |
| Buffer rimasti senza proprietario nel modello su 576 letture | 200 | 0 |
| Risposte riferite al brano errato su 576 | 0 | 0 |
| Letture senza dati nella sequenza separata di 54 | 20 | 0 |
| Buffer persi nella sequenza di 54 | 12 | 0 |

La suite cache ha superato 142 controlli e rilevato tutte le 20 alterazioni deliberate. Nei 15 casi di esaurimento memoria sono stati simulati tre fallimenti consecutivi per ognuna delle cinque occupazioni iniziali della cache e per ciascuna delle tre estensioni. Tutti i 15 tentativi successivi hanno recuperato i dati. Altri quattro casi coprono successo e fallimento delle richieste di pagina e di tag. Nella consegna locale le prove sono in Prove/cache.

## Controlli di regressione

- 185 richieste LINK, 1 173 risposte e 803 righe simulate. 6 417 allocazioni e altrettanti rilasci nel test delle pagine. Nessun errore nelle 365 018 verifiche del test.
- 10 752 righe fra brani già suonati e normali, 189 transizioni della selezione, 30 riproduzioni della sequenza di scorrimento e 420 eventi del browser.
- 15 gruppi di regressione SH4 e cinque integrazioni. Hot Cue 260/260, Gate 18/18 e 2 048 casi di salvataggio delle impostazioni.
- Nelle prove della fase, zero errori su 1 680 campioni remoti, 1 800 posizioni all’uscita dal loop e 224 fotogrammi di continuità. La frequenza reale del display e la latenza audio non sono misurate.

## Integrità

Le due compilazioni e la ricompilazione dai sorgenti estratti hanno fornito gli stessi byte di applicazione e del flusso compresso. La differenza nell’applicazione decompressa è di 620 byte, limitata ai moduli della cache, ai riferimenti alle funzioni e alla versione. Il controllo dei limiti e dei byte estranei alle aree autorizzate non ha rilevato differenze inattese.

Il componente MAIN misura 18 606 282 byte. La lettura indipendente controlla 238 543 record, CRC16, decompressione e impronta. Il parser nativo in simulazione confronta 8 257 536 byte di staging. Il banco include nove prove negative del contenitore e sette del solo MAIN. Il verificatore USB è provato con otto casi in Chrome offline.

SHA-256 del solo XDJ700M.UPD

`34bde5aab82b36a1d3546d08cbf994558d8acedda92db195c33cd5fe3acfefb0`

Il modello non riproduce il montaggio simultaneo di due dispositivi, la contesa fra task, i tempi di rete, le condizioni elettriche, l’audio o la memoria effettiva dei lettori. Per la verifica sul campo seguire il [collaudo](COLLAUDO.md).
