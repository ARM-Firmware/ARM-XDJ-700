# Ricompilare MAIN 3.10 TEST

La base è l’applicazione decompressa della 3.09 TEST di 20 368 432 byte con SHA-256 `8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9`. Nell’archivio SORGENTI.zip si trovano la cartella 310 e la base precedente in Base/SORGENTI.zip. Nel repository pubblico la cartella corrispondente è project/phase310.

Usare Python 3 con le asserzioni attive. Impostare SH_ELF_BIN sulla cartella GNU SuperH con sh-elf-gcc 13.2.0, objcopy e objdump per Windows. Dalla cartella 310 eseguire

```text
python -B build310.py percorso/309/candidate_application.bin prova
```

Il costruttore verifica l’impronta della base e dei tre moduli anlz.S, reserve.S ed entry.S. L’applicazione deve avere SHA-256 `1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28`. Non usare il file decompresso sul lettore.

Per le prove specifiche inserire l’applicazione decompressa 3.09 in safe/candidate_application.bin e l’applicazione 3.10 in qa/arma/candidate_application.bin. Eseguire `python -B tagtests/run.py` e `python -B memory310.py`. Le rispettive verifiche sono in qa/tagtest/result.json e qa/memory310.json. L’interprete e le assunzioni sono descritti in tagtests/README.md.

Le prove di integrazione del laboratorio usano inoltre le cartelle precedenti phase252, phase300 e phase301–309, i due originali, i file di controllo, GNU GDB SH4, NumPy, Pillow e gli strumenti di compressione. Gli eseguibili e gli originali commerciali sono dipendenze esterne. Gli script di laboratorio conservano i nomi storici.

Il generatore del sito crea un singolo MAIN a partire dagli originali XDJ-700 1.15 e XDJ-1000MK2 1.45. Non sono inclusi i binari originali.
