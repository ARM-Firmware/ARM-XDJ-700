from pathlib import Path
import hashlib,shutil,json,zipfile
P=Path(__file__).resolve().parent
R=P.parents[1];old=P.parent/'phase311';release=R/'outputs/ARM_XDJ700_MAIN_3.11_TEST'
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
backup(Path(str(release)+'.zip'),'913677758891d43a2ae01da77c8a7e18e36384df6a4629e33b168591ce35b298')
with zipfile.ZipFile(str(release)+'.zip') as z:
 assert not z.testzip() and len(z.infolist())==102
 for n in z.namelist():
  f=release/Path(n).relative_to(release.name)
  pin(f,hashlib.sha256(z.read(n)).hexdigest())
for name in ['XDJ700M.UPD','RICEVUTA.json','SHA256SUMS.txt']:backup(release/name,h(release/name))
backup(old/'qa/arma/candidate_application.bin','cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93')
assert h(P/'safe/XDJ700M.UPD')=='e7e4aa3ce05843440bcd941dccc836e19a6095b07fa785c240e98e2a49cea931'
for n,v in json.loads((old/'protected.json').read_text()).items():
 pin(R/n,v)
for f in old.iterdir():
 if f.is_file():pin(f,h(f))
p=P/'protected.json'
if p.exists():assert json.loads(p.read_text())==protected
else:p.write_text(json.dumps(protected,indent=2))
print('Protected',len(protected),'files. 3.11 backup OK')
