from pathlib import Path
import hashlib,json
base=Path(__file__).resolve().parent
lab=base.parents[1]/'phase312'
tests=lab.parent/'phase252/tests'
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
raw=sha(lab/'qa/arma/candidate_application.bin')
assert raw=='03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c'
results={}
for f in ('combo2048','recover420'):
 path=base/(f+'.json')
 evidence=json.loads(path.read_text())
 assert evidence['passed'] and evidence['raw']==raw
 for n,h in evidence['fixture'].items():
  p=next(folder/n for folder in (base,lab,tests) if (folder/n).exists())
  assert sha(p)==h,n
 results[f]={'file':path.name,'sha256':sha(path),'stats':evidence['stats']}
a=results['combo2048']['stats']
b=results['recover420']['stats']
assert a['changes']==4095 and a['checks']==5036856 and a['failures']==0
assert a['fallback']==a['plain']==64 and a['alloc']==a['freed']==83070 and a['queries']==a['closed']==53696
assert b['denied']==420 and b['served']==840 and b['failures']==b['normal']==b['paired']==b['warnings']==0
assert b['alloc']==b['freed']==28000 and b['queries']==b['closed']==6220 and b['checks']==1505140
summary={'raw':raw,'passed':True,'hardware':False,'checks':a['checks']+b['checks'],'failures':0,'tests':results,
 'metodo':['Stessa sessione SH4 per 4096 pagine USB e LINK alternate. Tre percorsi nativi di pulizia liste, 6 posizioni, 1-7 righe, ruoli inversi, ID e titoli ricorrenti ma nuove iniziali di artista e tonalita. Inclusi 64 ripieghi quando manca spazio per i metadati remoti.',
 'Seconda sessione. In 420 cicli una normale pagina LINK, un rifiuto di 72 byte per la richiesta di pagina, quindi una nuova richiesta esplicita, senza riavvio tra i tentativi. Verificati entrambi i percorsi a partire dai chiamanti SH4. Il rifiuto restituisce zero senza invio e senza allocazioni residue. Tutte le nuove richieste esplicite riescono.'],
 'limiti':['Record e query del database, servizi del lettore, allocatore, trasporto e selezione delle sorgenti simulati. Le transizioni sono indotte dal banco con pulizia esplicita della lista. Nessun montaggio USB reale, task concorrente, DSP, rete fisica, UI completa, misurazione di latenze, verifica del retry automatico o durata in ore.',
 'La protezione da memoria insufficiente puo lasciare una pagina senza righe. Verificare che sul lettore la schermata riprenda rispondendo alla selezione successiva. Non dimostrata la causa del blocco con due chiavette.',
 'Il simulatore GDB segnala una descrizione XML della memoria incompleta. Immagine ripristinata da 0x08000000 a 0x0936cc30, entrambe le sessioni concluse regolarmente con contatori attesi.'],
 'reproduce':['python -B simulate.py 2048','python -B resilience.py 420','python -B collect.py']}
(base/'report.json').write_text(json.dumps(summary,indent=2))
print(summary['checks'],sha(base/'report.json'))
