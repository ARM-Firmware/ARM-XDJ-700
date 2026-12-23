from pathlib import Path
import hashlib,shutil,json,zipfile
P=Path(__file__).resolve().parent
R=P.parents[1];old=P.parent/'phase310';release=R/'outputs/ARM_XDJ700_MAIN_3.10_TEST'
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
backup(Path(str(release)+'.zip'),'60bd464fb5070d80c7df16c0be6de0c97bc15a10f1e6166d1c3d075339bf36a3')
with zipfile.ZipFile(str(release)+'.zip') as z:
 assert not z.testzip() and len(z.infolist())==87
 for n in z.namelist():
  f=release/Path(n).relative_to(release.name)
  pin(f,hashlib.sha256(z.read(n)).hexdigest())
for name in ['XDJ700M.UPD','RICEVUTA.json','SHA256SUMS.txt']:backup(release/name,h(release/name))
backup(old/'qa/arma/candidate_application.bin','1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28')
assert h(P/'safe/XDJ700M.UPD')=='34bde5aab82b36a1d3546d08cbf994558d8acedda92db195c33cd5fe3acfefb0'
for n,v in json.loads((old/'protected.json').read_text()).items():
 if n.endswith('.UPD'):pin(R/n,v)
for f in old.iterdir():
 if f.is_file():pin(f,h(f))
p=P/'protected.json'
if p.exists():assert json.loads(p.read_text())==protected
else:p.write_text(json.dumps(protected,indent=2))
print('Protected',len(protected),'files. 3.10 backup OK')
