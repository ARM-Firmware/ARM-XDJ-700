# Riprodurre MAIN 3.05 TEST

Il file Base/SORGENTI.zip conserva la 3.04 con i suoi prerequisiti. Per ricompilare la modifica estrarre SORGENTI.zip e partire dalla cartella 305. Usare l'applicazione 3.04 già decompressa di 20 368 432 byte, SHA-256 60ace9f93bff9a394f13d5023839566bbc3f11ba313055480b647fe36a4e14c9.

Impostare SH_ELF_BIN alla cartella degli strumenti GNU SuperH, con sh-elf-gcc 13.2.0, libgcc, objdump e objcopy. Usare Python 3 con le asserzioni attive. Il comando produce l'applicazione intermedia, la mappa, il disassemblato e il registro delle aree modificate.

```text
python -B build305.py percorso/della/304/candidate_application.bin prova
```

Confrontare il risultato con application_sha256 in RICEVUTA.json. Nel laboratorio la seconda compilazione usa il secondo originale conservato e due cartelle di destinazione distinte. Ogni applicazione viene compressa separatamente con lzss_optimal.exe. La ricompilazione da archivio ripete entrambi i confronti.

Il laboratorio completo richiede anche il simulatore GDB SH4, NumPy e le cartelle phase252, phase300, phase302, phase303 e phase304, con i rispettivi ingressi, prove, strumenti e versioni protette. I binari e i firmware commerciali originali restano dipendenze esterne. Gli script di laboratorio presuppongono la struttura originale e cartelle di uscita nuove.

Dopo le due build in qa/arma e qa/armb, eseguire prepare305.py, check305.py, regress.py, extra305.py, native303.py, route303.py, link303.py, cells_test.py, container_lab.py, main_only.py e readback305.py. La preparazione dei sorgenti usa release305.py sources. Il confezionamento verifica i risultati legati alla build e blocca la sovrascrittura. La directory della 3.04 TEST e il ripristino restano separati.

Per generare direttamente il file dalla coppia di originali ufficiali si può usare il generatore locale separato per ARM 3.05. Controllare il digest finale prima di qualsiasi prova.
