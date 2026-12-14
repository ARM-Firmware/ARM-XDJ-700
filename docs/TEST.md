# Generatore ARM 3.08 · Verifiche del 14 dicembre 2026

Il riferimento è il file MAIN da 18 604 956 byte del laboratorio. SHA-256 `5f97ea6e12dcbfe851f36786847bdb2f313f72e5be4aa6117ab7b5466881c759`.

- Il test Node esegue il codice del worker estratto da index.html. Verifica il rifiuto della generazione senza ingressi, di file troppo piccoli, di uno ZIP troncato e di un file di lunghezza valida con hash errato. Con XDJ700.UPD e lo ZIP originale MK2 controlla ogni byte del risultato.
- Prova in Chrome su Windows senza connessione. Generazione, download, controllo della copia con nome esatto e di quella con nome errato, riconoscimento della 3.06 e della 3.07 TEST per SHA-256 anche con nome identico, rifiuto di un UPD alterato, azzeramento. Confronto binario con l'UPD MAIN di laboratorio. Nessuna richiesta HTTP durante la prova offline.
- Controlli delle viste Performance e Browser, cambio banco, Gate, selezione, testi lunghi, confronto delle quattro righe già suonate e lingua. Controllo dell’ingombro orizzontale a 320, 390, 768, 1024 e 1440 pixel. L’anteprima è illustrativa e non misura la velocità del firmware.
- Il proprietario ha dato un riscontro positivo sulla 3.08 a seguito del problema dei brani già suonati. La durata della prova e la configurazione LINK restano da documentare. La [prova software di MAIN](REPORT_TEST.md) e il [collaudo sul dispositivo](COLLAUDO.md) sono separati. Restano aperti il collaudo completo con due lettori e la verifica dopo eventuale pubblicazione su GitHub Pages.

La pagina è stata aperta anche con un indirizzo GitHub Pages simulato in locale. Sono stati controllati il collegamento al repository, la vista Browser alle cinque larghezze in inglese e in italiano e il confronto tra le due versioni. Il test non comporta una pubblicazione online.
