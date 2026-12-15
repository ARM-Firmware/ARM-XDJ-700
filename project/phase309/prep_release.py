"""Migrate the local 3.08 package checks, preserving version guards."""
from pathlib import Path
import hashlib,sys,importlib.util
p=Path(__file__).resolve().parent
old=p.parent/'phase308'
def original(n):return (old/n).read_text(encoding='utf-8')
def out(n,v):(p/n).write_text(v,encoding='utf-8')
def change(t,subs):
 for a,b in subs:
  assert a in t,a
  t=t.replace(a,b)
 return t
a308='136f8a10d9e83295a6f013a840718abfd145b4a3bb8e57566daeabfb7c9c5f9a'
a309='8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9'
stream='3af0eb54a2319ee46cfc62325f3883c520880998291c86f425c6ec3f4c622d23'
u308='5f97ea6e12dcbfe851f36786847bdb2f313f72e5be4aa6117ab7b5466881c759'
assert hashlib.sha256((p/'qa/arma/candidate_application.bin').read_bytes()).hexdigest()==a309
assert hashlib.sha256((p/'qa/armb/measure.lzss').read_bytes()).hexdigest()==stream
out('reference309.py',change(original('reference308.py'),[('3.07','3.08'),('0efb278a8c8c9ce778e9ddef08e834d101911e663dea724e825e2d54e1577591',u308),('f1dafc4acafbc062f928acb2fe83685e3ad322b167725b361d81b73c472b387b',stream),("b'8'","b'9'")]))
from reference309 import reference
ref=reference()
print(ref,hex(ref['extent']))
t=change(original('readback308.py'),[(a308,a309),(u308,ref['sha']),('18604956',str(ref['size'])),('7764352',str(ref['extent'])),('238526',str(ref['records'])),('3.08','3.09'),('standalone308','standalone309')])
out('readback309.py',t)
t=change(original('Verifica_USB_308.html'),[('3.08','3.09'),(u308,ref['sha']),('const known={',"const known={'"+u308+"':'3.08',"),('[18604956,18604488]',f"[{ref['size']},18604956,18604488]")])
out('Verifica_USB_309.html',t)
t=change(original('release308.py'),[('308','309'),('3.08','3.09'),('3.07','3.08'),('6a1f904db4eeccf601158abb75672ce71459089b1fac546296bf0cc1b97228ea','6196e1c3142e99a84d1d1af72ae87adfb81a2f434f7bcf423d69711420cb693c'),('18604956',str(ref['size'])),('7764352',str(ref['extent'])),('238526',str(ref['records'])),('4920',str(ref['crc'])),('len(usb[\'results\'])==6','len(usb[\'results\'])==7'),("('prior',5373,78)","('control307',5373,78),('prior',0,0)"),("('prior.log','trial.log','result.json'):\n  files['Prove/Played/","('control307.log','prior.log','trial.log','result.json'):\n  files['Prove/Played/")])
t=t.replace(" files['XDJ700M.UPD']=data",""" import loop309
 loop309.check()
 loop=js(qa/'loop309.json')
 assert loop['raw']==image_hash and not loop['hardware']
 files['Prove/loop309.json']=(qa/'loop309.json').read_bytes()
 files['CREDITI.md']=(P/'CREDITI.md').read_bytes()
 files['XDJ700M.UPD']=data""")
t=t.replace(" files['RICEVUTA.json']"," receipt['display']=js(qa/'audit309.json')['display']\n receipt['loop']=loop\n files['RICEVUTA.json']")
out('release309.py',t)
s=original('check308.py')
t=s[s.index('def h('):s.index('def independent()')]
t+='def browser():\n prev=P.parent/\'phase308\'\n'+s[s.index(' assert raw[0x12a1c3e'):s.index(' report=dict(raw=')]
t=t.replace('(prior,{4,47,90})','(prior,{4,47,90,91,96})').replace("'3.08'","'3.09'").replace("'3.07'","'3.08'")
t+=' return len(left),probes\n'
r=(p/'check309.py').read_text(encoding='utf-8')
if 'def browser():' not in r:
 r=r.replace('def independent():',t+'def independent():').replace(' report=dict(raw=',' pairs,probes=browser()\n report=dict(branch_pairs=pairs,filter_probes=probes,raw=')
 r=r.replace('from xdjtools.sh4emu import CPU_tweaks as CPU','from xdjtools.sh4emu import CPU_tweaks as CPU')
 out('check309.py',r)
