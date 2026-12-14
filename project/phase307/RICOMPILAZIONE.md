# Riprodurre MAIN 3.07 TEST

Il file Base/SORGENTI.zip conserva la 3.06 con i suoi prerequisiti. Per ricompilare la modifica estrarre SORGENTI.zip e partire dalla cartella 307. Usare l'applicazione 3.06 già decompressa di 20 368 432 byte, SHA-256 ab4a4dc86b8116c0d9369e5f7de68955decf90a594acb90f9548e214ff5725d5.

Impostare SH_ELF_BIN alla cartella degli strumenti GNU SuperH, con sh-elf-gcc 13.2.0, libgcc, objdump e objcopy. Usare Python 3 con le asserzioni attive. Il comando produce l'applicazione intermedia, il codice del selettore di scorrimento, il disassemblato e il registro delle aree modificate.

```text
python -B build307.py percorso/della/306/candidate_application.bin prova
```

Confrontare il risultato con application_sha256 in RICEVUTA.json. Nel laboratorio la seconda compilazione usa il secondo originale conservato e due cartelle di destinazione distinte. Ogni applicazione viene compressa separatamente con lzss_optimal.exe. La ricompilazione da archivio ripete entrambi i confronti.

Il laboratorio completo richiede anche il simulatore GDB SH4, Pillow, NumPy e le cartelle phase252, phase300, phase302, phase303, phase304, phase305 e phase306, con i rispettivi ingressi, prove, strumenti e versioni protette. I binari e i firmware commerciali originali restano dipendenze esterne. Gli script di laboratorio presuppongono la struttura originale e cartelle di uscita nuove.

Dopo le due build in qa/arma e qa/armb, eseguire prepare307.py, check307.py, regress.py, extra307.py, native303.py, route303.py, link303.py, cells_test.py, real_page.py, selection.py, replay307.py, events.py, bridge307.py, proof307.py, reference307.py, container_lab.py, main_only.py e readback307.py. La preparazione dei sorgenti usa release307.py sources. Il confezionamento verifica i risultati legati alla build e blocca la sovrascrittura. La directory della 3.06 TEST e il ripristino restano separati.


Il codice nuovo è in wheel.S. page.S è il sorgente conservato della 3.06 e rimane incluso per riferimento. La copia di lavoro usata per il collaudo è phase307c. reference307.py verifica la previsione del digest dai record precedenti prima della rilettura.
