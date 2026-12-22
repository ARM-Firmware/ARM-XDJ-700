# ARM XDJ-700 · MAIN 3.10 TEST

## Due sorgenti USB e PRO DJ LINK

- Quando lo stesso brano richiede dati DAT, EXT e 2EX in successione, la cache conserva le liste di dati già valide per quel record. Il recupero richiede l’identità della traccia e dello slot. La capacità resta di quattro record.
- Se manca memoria per un tag waveform o per una richiesta di pagina, il controllo torna al percorso di errore del firmware prima di usare il buffer.
- Un inserimento fallito nella cache ripristina il numero delle voci valide, pulisce lo slot vuoto e rilascia le risorse temporanee del caricamento rimasto incompleto. Una voce già espulsa viene ricaricata solo su richiesta.

## Continuità con la 3.09

Rimangono invariati il disegno delle waveform, il periodo di aggiornamento della GUI, i Phase Meter 1 e 2, i comandi Performance, la regolazione del pitch e il protocollo LINK. Nessun nuovo processo in background e nessuna modifica al driver USB, al motore audio o al componente PANL.

La regressione della cache è riproducibile in simulazione. La conferma che sia anche la causa del blocco con due chiavette richiede la prova sui due lettori. Vedere [rapporto](REPORT_TEST.md) e [collaudo](COLLAUDO.md).
