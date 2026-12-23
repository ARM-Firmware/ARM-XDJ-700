# ARM · XDJ-700 MAIN 3.12 TEST

[Apri il generatore](https://arm-firmware.github.io/ARM-XDJ-700/) · [English release notes](docs/RELEASE.md)

Il ciclo di conversione della griglia scende da 17 a 12 istruzioni per beat. Su otto caricamenti simulati abbiamo misurato il 25,57% di istruzioni in meno rispetto alla 3.11. Restano le protezioni per le griglie lunghe e la nuova gestione di Beat Jump.

![Anteprima web del progetto ARM](docs/preview.png)

**Versione sperimentale indipendente.** La conferma con due chiavette e due lettori collegati via LINK richiede una prova reale. Un aggiornamento non ufficiale può rendere inutilizzabile il dispositivo. Consulta il [rapporto software](docs/REPORT_TEST.md) e il [collaudo](docs/COLLAUDO.md). Progetto senza affiliazione con Pioneer DJ o AlphaTheta.

## Cosa cambia dalla 3.10

- **Griglie** — Con memoria disponibile la conversione conserva fino a 65.535 beat. Se la memoria scarseggia, il lettore protegge la griglia del brano attivo. Un’area di riserva libera accoglie al massimo 4.095 beat. Quando lo spazio non basta, la nuova griglia può essere assente.
- **Beat Jump** — Fino a 12 comandi in attesa, al massimo 8 per ciclo. Un comando in coda da più di 125 ms viene scartato. Se la coda è piena, un altro comando può essere rifiutato.
- **Costo della conversione** — Nelle stesse otto prove simulate sono state eseguite 51.022 istruzioni SH-4, contro 68.554 nella 3.11 e 68.264 nella 3.10. Tutti i 74 casi misurati migliorano rispetto alla 3.11. Per griglie sintetiche di 1–9 beat alcuni casi restano più costosi rispetto alla 3.10. Tempi reali e FPS richiedono misure sul lettore.

## Funzioni

- Otto Hot Cue colorati su due banchi, Gate Cue, Beat Jump e sei Beat Loop.
- Playlist rekordbox a sette righe con copertine, titolo, artista, BPM e tonalità colorata. Per la vista estesa via LINK usare la 3.12 sui due lettori.
- Precision Pitch, BPM a due decimali, waveform Blue, RGB e 3-Band, Phase Meter Type 1 e Type 2, Vinyl Brake, Shortcut e Track Filter.

[Novità della 3.12](docs/CHANGELOG.md) · [Note in inglese](docs/RELEASE.md) · [Generatore](index.html)

[Anteprima del browser](docs/playlist.png) · [Risultati delle prove sulla 3.12](docs/REPORT_TEST.md)

## Uso locale

Aprire index.html in un browser desktop recente. Servono due originali ottenuti direttamente dal produttore.

- [XDJ-700 1.15](https://www.pioneerdj.com/en/news/2024/xdj-700-firmware-update-ver-115/) · XDJ700.UPD
- [XDJ-1000MK2 1.45](https://www.pioneerdj.com/en/news/2024/xdj-models-and-squid-firmware/) · XDJ1KMK2.UPD

Selezionare i due ZIP o UPD, leggere le avvertenze e generare il file. Il browser controlla gli hash degli originali e del risultato. Con «Verifica copia USB» scegliere XDJ700M.UPD direttamente sulla chiavetta. La pagina riconosce anche le versioni precedenti 3.06, 3.07, 3.08, 3.09, 3.10 e 3.11 TEST. I file restano sul computer. Il sito non installa nulla sul lettore e non comunica con dispositivi esterni.

| Destinazione | Contenuto |
|---|---|
| XDJ-700 | MAIN 3.12 TEST |
| Nome esatto | XDJ700M.UPD |
| Dimensione | 18 607 530 byte |
| SHA-256 | `abdd4677dec3c2c5dd33c3207544d331fb64e30ca66ec3ffde915810e43ac0f6` |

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

Il browser conserva per 30 giorni la scelta e, in caso di consenso, un identificatore casuale. Il servizio riceve il tipo di evento, il codice del canale di raccolta, la categoria di provenienza, l’identificatore e un codice casuale per scartare gli invii duplicati. Il database usa il giorno italiano, un identificatore trasformato e il Paese stimato se disponibile. Le richieste di rete comportano il trattamento dell’IP da parte dell’hosting. La finestra dei conteggi è di 90 giorni, con pulizia agli invii successivi. Non vengono inviati file, nomi, hash degli UPD o indirizzi di provenienza completi. Le statistiche sono riservate al titolare.
