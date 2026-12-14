# Riprodurre MAIN 3.08 TEST

Il file Base/SORGENTI.zip conserva la 3.07 con i suoi prerequisiti. Per ricompilare la modifica estrarre SORGENTI.zip e partire dalla cartella 308. Usare l'applicazione 3.07 già decompressa di 20 368 432 byte, SHA-256 0c9cbee6877bdde114995b4c87c7bebcd9602a80a6b65303dff7152e0cb5d9e2.

Impostare SH_ELF_BIN alla cartella degli strumenti GNU SuperH, con sh-elf-gcc 13.2.0, libgcc, objdump e objcopy. Usare Python 3 con le asserzioni attive. Il comando produce l'applicazione intermedia, il codice del filtro dei tipi di traccia, il disassemblato e il registro delle aree modificate.

```text
python -B build308.py percorso/della/307/candidate_application.bin prova
```

Confrontare il risultato con application_sha256 in RICEVUTA.json. Nel laboratorio la seconda compilazione usa il secondo originale conservato e due cartelle di destinazione distinte. Ogni applicazione viene compressa separatamente con lzss_optimal.exe. La ricompilazione da archivio ripete entrambi i confronti.

Il laboratorio completo richiede anche il simulatore GDB SH4, Pillow, NumPy e le cartelle phase252, phase300, phase302, phase303, phase304, phase305 e phase307c, con i rispettivi ingressi, prove, strumenti e versioni protette. I binari e i firmware commerciali originali restano dipendenze esterne. Gli script di laboratorio presuppongono la struttura originale e cartelle di uscita nuove.

Dopo le due build in qa/arma e qa/armb, eseguire prepare308.py, check308.py, regress.py, extra308.py, native303.py, route303.py, link303.py, cells_test.py, real_page.py, selection.py, replay308.py, events.py, bridge308.py, mixed308.py, played_test.py, proof308.py, reference308.py, container_lab.py, main_only.py e readback308.py. La preparazione dei sorgenti usa release308.py sources. Il confezionamento verifica i risultati legati alla build e blocca la sovrascrittura. La directory della 3.07 TEST e il ripristino restano separati.


La modifica è in played.S. Il codice in coda a partire da 0xc8 esprime la distanza verso il ramo di ripiego già presente. La build inserisce solo i primi 32 byte. L'area di lavoro è phase308. Predisporre safe con candidate_application.bin e XDJ700M.UPD della 3.07 TEST. Conservare il pacchetto della 3.07 nei percorsi di laboratorio. Il comando reference308.py calcola in modo indipendente il digest atteso a partire dal contenitore 3.07 e dalla seconda compressione.
