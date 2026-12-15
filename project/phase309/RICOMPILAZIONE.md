# Ricompilare MAIN 3.09 TEST

La base è l’applicazione decompressa della 3.08 TEST di 20 368 432 byte con SHA-256 `136f8a10d9e83295a6f013a840718abfd145b4a3bb8e57566daeabfb7c9c5f9a`. In SORGENTI.zip si trovano la cartella 309 e la base precedente in Base/SORGENTI.zip.

Usare Python 3 con le asserzioni attive. Impostare SH_ELF_BIN sulla cartella GNU SuperH con sh-elf-gcc 13.2.0, objcopy e objdump per Windows. Dalla cartella 309 eseguire

```text
python -B build309.py percorso/308/candidate_application.bin prova
```

Confrontare il file prodotto con l’impronta dell’applicazione in RICEVUTA.json. I sorgenti display.S, grid.S e phase.S non richiedono la rete. Il costruttore rifiuta una base diversa. L’archivio viene estratto in una cartella temporanea per ricompilare e confrontare anche la compressione LZSS.

Le prove di laboratorio usano inoltre le cartelle precedenti phase252, phase300 e phase301–308, i due originali, i file di controllo, GNU GDB SH4, NumPy, Pillow e gli strumenti di compressione. Gli eseguibili e gli originali commerciali sono dipendenze esterne. I controlli check309.py e loop309.py leggono le immagini in qa/arma e qa/armb, la base in safe e le impronte del laboratorio. I controlli specifici delle versioni precedenti conservano i nomi storici.

La ricetta pubblica del sito genera un singolo MAIN partendo dagli originali ufficiali XDJ-700 1.15 e XDJ-1000MK2 1.45. Non sono inclusi i binari originali.
