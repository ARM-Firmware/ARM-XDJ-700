# Riprodurre MAIN 3.06 TEST

Il file Base/SORGENTI.zip conserva la 3.05 con i suoi prerequisiti. Per ricompilare la modifica estrarre SORGENTI.zip e partire dalla cartella 306. Usare l'applicazione 3.05 già decompressa di 20 368 432 byte, SHA-256 1c4da256bc2971d694e2c205dae09240b2bad39e476f432c46b02ae6a8246ebc.

Impostare SH_ELF_BIN alla cartella degli strumenti GNU SuperH, con sh-elf-gcc 13.2.0, libgcc, objdump e objcopy. Usare Python 3 con le asserzioni attive. Il comando produce l'applicazione intermedia, il codice del selettore di scorrimento, il disassemblato e il registro delle aree modificate.

```text
python -B build306.py percorso/della/305/candidate_application.bin prova
```

Confrontare il risultato con application_sha256 in RICEVUTA.json. Nel laboratorio la seconda compilazione usa il secondo originale conservato e due cartelle di destinazione distinte. Ogni applicazione viene compressa separatamente con lzss_optimal.exe. La ricompilazione da archivio ripete entrambi i confronti.

Il laboratorio completo richiede anche il simulatore GDB SH4, Pillow, NumPy e le cartelle phase252, phase300, phase302, phase303, phase304 e phase305, con i rispettivi ingressi, prove, strumenti e versioni protette. I binari e i firmware commerciali originali restano dipendenze esterne. Gli script di laboratorio presuppongono la struttura originale e cartelle di uscita nuove.

Dopo le due build in qa/arma e qa/armb, eseguire prepare306.py, check306.py, regress.py, extra306.py, native303.py, route303.py, link303.py, cells_test.py, real_page.py, bridge306.py, proof306.py, container_lab.py, main_only.py e readback306.py. La preparazione dei sorgenti usa release306.py sources. Il confezionamento verifica i risultati legati alla build e blocca la sovrascrittura. La directory della 3.05 TEST e il ripristino restano separati.

