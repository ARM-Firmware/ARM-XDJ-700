# ARM · XDJ-700 MAIN 3.09 TEST

[Apri il generatore](https://arm-firmware.github.io/ARM-XDJ-700/) · [English release notes](docs/RELEASE.md)

La 3.09 punta a 30 FPS e corregge la lettura della beatgrid. Il Phase Meter Type 2 conserva la frazione di battuta anche durante una breve interruzione dei dati di fase LINK. Il browser mantiene la correzione della 3.08 per le righe già suonate.

![Anteprima web del progetto ARM](docs/preview.png)

**Versione sperimentale indipendente.** Gli FPS e l’allineamento dopo RELOOP/EXIT richiedono ancora una prova sui lettori. Un aggiornamento non ufficiale può rendere inutilizzabile il dispositivo. Consulta il [rapporto software](docs/REPORT_TEST.md) e il [collaudo](docs/COLLAUDO.md). Progetto senza affiliazione con Pioneer DJ o AlphaTheta.

## Funzioni

- Otto Hot Cue colorati su due banchi, Gate Cue, Beat Jump e sei Beat Loop.
- Playlist rekordbox a sette righe con copertine, titolo, artista, BPM e tonalità colorata. Per la vista estesa via LINK usare la 3.09 sui due lettori.
- Precision Pitch, BPM a due decimali, waveform Blue, RGB e 3-Band, Phase Meter Type 1 e Type 2, Vinyl Brake, Shortcut e Track Filter.

[Novità della 3.09](docs/CHANGELOG.md) · [Note in inglese](docs/RELEASE.md) · [Generatore](index.html)

[Anteprima del browser](docs/playlist.png) · [Risultati delle prove sulla 3.09](docs/REPORT_TEST.md)

## Uso locale

Aprire index.html in un browser desktop recente. Servono due originali ottenuti direttamente dal produttore.

- [XDJ-700 1.15](https://www.pioneerdj.com/en/news/2024/xdj-700-firmware-update-ver-115/) · XDJ700.UPD
- [XDJ-1000MK2 1.45](https://www.pioneerdj.com/en/news/2024/xdj-models-and-squid-firmware/) · XDJ1KMK2.UPD

Selezionare i due ZIP o UPD, leggere le avvertenze e generare il file. Il browser controlla gli hash degli originali e del risultato. Con «Verifica copia USB» scegliere XDJ700M.UPD direttamente sulla chiavetta. La pagina riconosce anche le versioni precedenti 3.06, 3.07 e 3.08 TEST. I file restano sul computer. Il sito non installa nulla sul lettore e non comunica con dispositivi esterni.

| Destinazione | Contenuto |
|---|---|
| XDJ-700 | MAIN 3.09 TEST |
| Nome esatto | XDJ700M.UPD |
| Dimensione | 18 605 112 byte |
| SHA-256 | `41def26d45840db3d3c9eead90e26a9736b55d127cbd91db3ccb752d3bc206d0` |

## Sviluppo

```text
python -B pack.py
node test/verify.cjs
node test/verify.cjs percorso/XDJ700.UPD percorso/MK2.zip percorso/XDJ700M.UPD
```

La prima riga rigenera index.html con Python 3 e la libreria standard. Con Node 22 o successivo, la seconda verifica i rifiuti. La terza verifica anche la generazione e confronta ogni byte con la build di riferimento locale. La pagina distribuita non richiede Node o Python.

Il codice della pagina e del generatore è in src. Il web worker applica la ricetta locale, comprime MAIN, crea i record e verifica l’output. recipe.py rigenera la ricetta dagli input RAW autorizzati del laboratorio. I moduli ARM sono in project. Per i prerequisiti e i limiti vedere [sorgenti](project/README.md), [crediti](CREDITI.md) e [preparazione di GitHub Pages](docs/PAGES.md).

## Statistiche facoltative

Solo sulla pagina online ufficiale, con consenso, il sito conta le visite, gli UPD generati con verifica completata e i clic sul download. Un clic non prova il salvataggio né l’installazione. La scelta non condiziona il funzionamento del generatore. La voce Statistiche nel piè di pagina consente di cambiare scelta. Le copie offline e gli altri domini non raccolgono eventi.

Il browser conserva per 30 giorni la scelta e, in caso di consenso, un identificatore casuale. Il servizio riceve il tipo di evento, la versione, la categoria di provenienza, l’identificatore e un codice casuale per scartare gli invii duplicati. Il database usa il giorno italiano, un identificatore trasformato e il Paese stimato se disponibile. Le richieste di rete comportano il trattamento dell’IP da parte dell’hosting. La finestra dei conteggi è di 90 giorni, con pulizia agli invii successivi. Non vengono inviati file, nomi, hash degli UPD o indirizzi di provenienza completi. Le statistiche sono riservate al titolare.
