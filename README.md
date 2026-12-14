# ARM · XDJ-700 MAIN 3.08 TEST

Generatore locale per XDJ-700 con interfaccia italiana e inglese. La 3.08 mantiene artista, BPM e tonalità a colori sui brani già suonati nelle playlist USB. Apri **Browser** nella demo e passa da 3.07 a 3.08 per confrontare le righe attenuate. La pagina contiene una demo interattiva, le funzioni delle versioni 3.00–3.08, il generatore, la verifica della copia USB e la guida.

![Anteprima web del progetto ARM](docs/preview.png)

**Versione sperimentale indipendente.** Il proprietario ha confermato il buon esito della prova della 3.08 sul suo lettore. La prova non copre tutte le configurazioni e gli scenari LINK. Un aggiornamento non ufficiale può rendere inutilizzabile il lettore. Consultare [prove](docs/TEST.md) e [collaudo](docs/COLLAUDO.md) prima di procedere. Progetto senza affiliazione con Pioneer DJ o AlphaTheta.

## Cosa cambia

- Otto Hot Cue colorati su due banchi, Gate Cue, Beat Jump e sei Beat Loop.
- Playlist rekordbox a sette righe con copertine, titolo, artista, BPM e tonalità colorata. Per la vista estesa via LINK usare la 3.08 sui due lettori.
- Precision Pitch, BPM a due decimali, waveform Blue, RGB e 3-Band, Phase Meter Type 1 e Type 2, Vinyl Brake, Shortcut e Track Filter.

[Novità della 3.08](docs/CHANGELOG.md) · [Note in inglese](docs/RELEASE.md) · [Generatore](index.html)

[Anteprima del browser](docs/playlist.png) · [Risultati delle prove sulla 3.08](docs/REPORT_TEST.md)

## Uso locale

Aprire index.html in un browser desktop recente. Servono due originali ottenuti direttamente dal produttore.

- [XDJ-700 1.15](https://www.pioneerdj.com/en/news/2024/xdj-700-firmware-update-ver-115/) · XDJ700.UPD
- [XDJ-1000MK2 1.45](https://www.pioneerdj.com/en/news/2024/xdj-models-and-squid-firmware/) · XDJ1KMK2.UPD

Selezionare i due ZIP o UPD, leggere le avvertenze e generare il file. Il browser controlla gli hash degli originali e del risultato. Con «Verifica copia USB» scegliere XDJ700M.UPD direttamente sulla chiavetta. La pagina riconosce anche le versioni precedenti 3.06 e 3.07 TEST. I file restano sul computer. Il sito non installa nulla sul lettore e non comunica con dispositivi esterni.

| Destinazione | Contenuto |
|---|---|
| XDJ-700 | MAIN 3.08 TEST |
| Nome esatto | XDJ700M.UPD |
| Dimensione | 18 604 956 byte |
| SHA-256 | `5f97ea6e12dcbfe851f36786847bdb2f313f72e5be4aa6117ab7b5466881c759` |

## Sviluppo

```text
python -B pack.py
node test/verify.cjs
node test/verify.cjs percorso/XDJ700.UPD percorso/MK2.zip percorso/XDJ700M.UPD
```

La prima riga rigenera index.html con Python 3 e la libreria standard. Con Node 22 o successivo, la seconda verifica i rifiuti. La terza verifica anche la generazione e confronta ogni byte con la build di riferimento locale. La pagina distribuita non richiede Node o Python.

Il codice della pagina e del generatore è in src. Il web worker applica la ricetta locale, comprime MAIN, crea i record e verifica l’output. recipe.py rigenera la ricetta dagli input RAW autorizzati del laboratorio. I moduli ARM sono in project. Per i prerequisiti e i limiti vedere [sorgenti](project/README.md), [crediti](CREDITI.md) e [preparazione di GitHub Pages](docs/PAGES.md).
