from pathlib import Path
import hashlib,json,shutil,zipfile
P=Path(__file__).resolve().parent
R=P.parents[1];old=P.parent/'phase309';release=R/'outputs/ARM_XDJ700_MAIN_3.09_TEST'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
protected={}
def pin(p,v):
 assert h(p)==v,p
 protected[str(p.relative_to(R) if p.is_relative_to(R) else p)]=v
def backup(p,v):
 pin(p,v)
 dest=P/'safe'/p.name
 if not dest.exists():shutil.copyfile(p,dest)
 pin(dest,v)
(P/'safe').mkdir(exist_ok=True)
backup(Path(str(release)+'.zip'),'d14f3fd1e6cae30e456a1d6383d35ee071033a540be42d1441e2ba57e79011fe')
with zipfile.ZipFile(str(release)+'.zip') as z:
 assert z.testzip() is None
 for n in z.namelist():
  f=release/Path(n).relative_to(release.name) if n.startswith(release.name+'/') else release/n
  pin(f,hashlib.sha256(z.read(n)).hexdigest())
for name in ['XDJ700M.UPD','RICEVUTA.json','SHA256SUMS.txt']:backup(release/name,h(release/name))
backup(old/'qa/arma/candidate_application.bin','8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9')
for n,v in json.loads((old/'protected.json').read_text()).items():
 if n.endswith('.UPD'):pin(R/n,v)
for f in old.iterdir():
 if f.is_file():pin(f,h(f))
p=P/'protected.json'
if p.exists():assert json.loads(p.read_text())==protected
else:p.write_text(json.dumps(protected,indent=2))
for n in ['qa/arma','qa/armb']:(P/n).mkdir(parents=True,exist_ok=True)
print('Protected',len(protected),'files. 3.09 backup OK')
