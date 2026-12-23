"""Build a read-back verified local TEST delivery. No device or network access."""
from readback311 import *
import io,zipfile,tempfile,hashlib
import check311,finalgate
qa=P/'qa'
folder='ARM_XDJ700_MAIN_3.11_TEST'
old=release.parent/'ARM_XDJ700_MAIN_3.10_TEST'
def packed(items):
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for k,v in sorted(items.items()):
   assert not Path(k).is_absolute() and '..' not in Path(k).parts and '\\' not in k
   z.writestr(k,v)
 return buf.getvalue()
def checkpack(data,items):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert not z.testzip()
  assert len(z.infolist())==len(items) and set(z.namelist())==set(items)
  for n,b in items.items():assert z.read(n)==b,n
def build_sources():
 files={f'311/{s.name}':s.read_bytes() for s in P.iterdir() if s.suffix in ('.py','.S','.c','.ld') and s.name not in ('asmhint.py','make311.py','labprep.py')}
 for k in finalgate.SOURCE_FILES:files['311/'+k]=(P/k).read_bytes()
 for k in finalgate.EXTERNAL:files['Laboratorio/'+k]=(P.parent/k).read_bytes()
 for n in ('run.py','sh4emu.py','verify_anlzfix.py','LICENSE','README.md'):
  files['311/tagtests/'+n]=(P/'tagtests'/n).read_bytes()
 for n in ('CREDITI.md','usb311.cjs','Verifica_USB_311.html'):
  files['311/'+n]=(P/n).read_bytes()
 for n in ('SORGENTI.zip','RICOMPILAZIONE.md','LICENSE'):
  files['Base/'+n]=(old/n).read_bytes()
 assert H(files['Base/SORGENTI.zip'])=='d6a35d3f99ae854c3661dcfd5b8a07f1a78a0187ed6313836dfd9efe033aa490'
 with zipfile.ZipFile(io.BytesIO(files['Base/SORGENTI.zip'])) as z:
  assert z.testzip() is None and not any(k.lower().endswith('.upd') for k in z.namelist())
 files['311/RICOMPILAZIONE.md']=(P/'RICOMPILAZIONE.md').read_bytes()
 s=packed(files)
 checkpack(s,files)
 with tempfile.TemporaryDirectory(dir=qa) as scratch:
  scratch=Path(scratch)
  with zipfile.ZipFile(io.BytesIO(s)) as z:z.extractall(scratch)
  tmp=scratch/'311'
  subprocess.run([sys.executable,'-B',tmp/'build311.py',P/'safe/candidate_application.bin',tmp/'build'],check=True,cwd=tmp,env={**os.environ,'SH_ELF_BIN':str(tc)})
  for n in ('candidate_application.bin','LAB.json'):
   assert (tmp/'build'/n).read_bytes()==(app.parent/n).read_bytes()
  subprocess.run([A/'tools/lzss_optimal.exe',tmp/'build/candidate_application.bin',tmp/'build/measure.lzss'],cwd=tmp,check=True)
  assert (tmp/'build/measure.lzss').read_bytes()==(app.parent/'measure.lzss').read_bytes()
 (qa/'source311.zip').write_bytes(s)
 (qa/'source311.json').write_text(json.dumps({'archive':H(s),'raw':H(raw),'stream':H((app.parent/'measure.lzss').read_bytes()),'rebuilt_from_archive':True,'exact':True,'files':{n:H(b) for n,b in files.items()}},indent=2))
def items():
 check311.independent()
 from reference311 import reference
 ref=reference()
 assert ref==dict(sha=upd_hash,size=18607452,extent=7765376,records=238558,crc=13460)
 assert H(raw)==image_hash
 assert js(V/'suite.json')['tests']==dict.fromkeys(tasks,0) and js(V/'suite.json')['raw']==image_hash
 files={}
 for n in ['CHANGELOG.md','LEGGIMI.md','COLLAUDO.md','REPORT_TEST.md','RICOMPILAZIONE.md']:
  files[n]=(P/n).read_bytes()
 files['LICENSE']=(old/'LICENSE').read_bytes()
 files['Verifica_USB_311.html']=(P/'Verifica_USB_311.html').read_bytes()
 files['Prove/usbcheck.json']=(qa/'usbcheck.json').read_bytes()
 usb=js(qa/'usbcheck.json')
 assert usb['checker']==H(files['Verifica_USB_311.html']) and usb['upd']==upd_hash
 assert not usb['errors'] and not usb['net'] and len(usb['results'])==9
 files['SORGENTI.zip']=(qa/'source311.zip').read_bytes()
 sm=js(qa/'source311.json')
 assert sm['raw']==image_hash and sm['archive']==H(files['SORGENTI.zip']) and sm['exact']
 for k,v in sm['files'].items():assert H(((P if k.startswith('311/') else P.parent if k.startswith('Laboratorio/') else old)/k.split('/',1)[1]).read_bytes())==v
 tags=js(qa/'tagtest/result.json')
 guard=js(qa/'memory311.json')
 assert guard['raw']==tags['candidate_sha256']==image_hash
 assert guard['base']==js(qa/'audit311.json')['base']
 assert tags['baseline_sha256']=='8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9'
 assert guard['passed'] and (guard['failed_inserts'],guard['retries'],guard['guard_cases'])==(45,15,4)
 assert guard['fixture']==H((P/'memory311.py').read_bytes())
 assert tags['result']=='OK' and tags['checks']==tags['passed']==142 and tags['mutations_rejected']==20
 for k,v in tags['source_sha256'].items():assert H((P/'tagtests'/k).read_bytes())==v
 a,b=[tags['compared'][k]['alternating'] for k in ('3.09','3.11')]
 assert a['reads']==b['reads']==576 and a['trace_sha256']==b['trace_sha256']
 assert (a['lost_tags'],a['missing'],b['lost_tags'],b['missing'],b['wrong'])==(200,90,0,0,0)
 e=tags['compared']['3.11']['e2e']
 assert e['reads']==54 and not any(e[k] for k in ('bad','leak','dfree','twice','wrong'))
 files['Prove/cache/result.json']=(qa/'tagtest/result.json').read_bytes()
 files['Prove/cache/memory311.json']=(qa/'memory311.json').read_bytes()
 played=js(qa/'played/result.json')
 assert played['trial']['raw']==played['raw']==image_hash and played['prior']['raw']==js(qa/'audit311.json')['base']
 assert played['fixture']==H((P/'played_test.c').read_bytes()) and played['route_fixture']==H((P/'route303.c').read_bytes())
 for label,miss,mask in [('control307',5373,78),('prior',0,0),('trial',0,0)]:
  st=played[label]
  assert (st['failures'],st['stale'],st['misses'],st['photo'],st['played'],st['regular'])==(0,0,miss,mask,5373,5379)
 for name in ('control307.log','prior.log','trial.log','result.json'):
  files['Prove/Played/'+name]=(qa/'played'/name).read_bytes()
 route=js(qa/'route/result.json')
 assert route['raw']==image_hash and not route['failures'] and route['checks']>44000
 assert route['cases']>=257 and route['fixture']==H((P/'route303.c').read_bytes())
 assert 'WARM name queries=0x00000000 on 140 row returns' in (qa/'route/candidate.log').read_text()
 for name in ('candidate.log','result.json'):
  files['Prove/metadata/'+name]=(qa/'route'/name).read_bytes()
 cells=js(qa/'cells/result.json')
 assert cells['raw']==image_hash and cells['fixture']==H((P/'cells_test.c').read_bytes()) and not cells['failures'] and cells['cases']==224 and cells['marquees']==32
 for name in ('candidate.log','result.json'):
  files['Prove/Celle/'+name]=(qa/'cells'/name).read_bytes()
 proof=js(qa/'cells/proof.json')
 files['Anteprime/Playlist_311.png']=(qa/'Playlist_311.png').read_bytes()
 assert proof['raw']==image_hash and proof['sha256']==H(files['Anteprime/Playlist_311.png']) and proof['compared_masks']==14
 files['Prove/Celle/proof.json']=(qa/'cells/proof.json').read_bytes()
 page=js(qa/'fullpage/result.json')
 assert page['raw']==page['trial']['raw']==image_hash and page['prior']['raw']==js(qa/'audit311.json')['base']
 assert page['fixture']==H((P/'real_page.c').read_bytes()) and page['base_fixture']==H((P/'page_base.c').read_bytes())
 for test,z in [('prior',1),('trial',1)]:
  st=page[test]
  assert st['cases']==42 and st['failures']==0
  assert [st[k] for k in ('painted','automatic','frames','draws','cursors')]==[245*z,14*z,224*z,462*z,35*z]
 for name in ('prior.log','trial.log','result.json'):
  files['Prove/Pagina/'+name]=(qa/'fullpage'/name).read_bytes()
 files['Prove/Impronta.json']=json.dumps(ref,indent=2).encode()
 for k in ('wheel','replay'):
  w=js(qa/k/'result.json')
  assert w['raw']==w['trial']['raw']==image_hash and w['prior']['raw']==js(qa/'audit311.json')['base']
  assert w['base_fixture']==page['base_fixture'] and w['page']==page['fixture']
  if k=='wheel':
   assert w['fixture']==H((P/'selection.c').read_bytes())
  else:
   assert w['generator']==H((P/'replay311.py').read_bytes()) and w['fixture']==H((qa/k/'replay.c').read_bytes())
   assert w['source']==H((P/'selection.c').read_bytes())
  for label,z in [('prior',0),('trial',0)]:
   t=w[label]
   assert not t['failures']
   if k=='wheel':
    assert t['transitions']==189
    assert (t['residual'],t['staleDraw'],t['late'],t['reuse'])==(147*z,126*z,294*(1-z),42*(1-z))
   else:
    assert t['transitions']==30 and t['residual']==t['staleDraw']==30*z
  for n in ('prior.log','trial.log','result.json'):
   files['Prove/'+k+'/'+n]=(qa/k/n).read_bytes()
 events=js(qa/'events/result.json')
 assert events['raw']==events['trial']['raw']==image_hash
 assert events['fixture']==H((P/'events.c').read_bytes()) and events['base_fixture']==page['base_fixture']
 assert events['trial']['cases']==420 and events['trial']['stops']==42 and events['trial']['failures']==0
 for k in ('trial.log','result.json'):
  files['Prove/Eventi/'+k]=(qa/'events'/k).read_bytes()
 bridge=js(qa/'bridge/result.json')
 assert bridge['raw']==image_hash and bridge['route_checks']==bridge['link_checks']==3229
 for k,v in bridge['fixtures'].items():assert H((P/k).read_bytes())==v
 for path in ('route','link'):
  assert H((qa/'bridge'/(path+'.bin')).read_bytes())==bridge['route']==bridge['link']
 for name in ('route.log','link.log','route_show.log','link_show.log','result.json'):
  files['Prove/Passaggio/'+name]=(qa/'bridge'/name).read_bytes()
 mix=js(qa/'mixed/result.json')
 assert mix['raw']==image_hash and mix['route_checks']==mix['link_checks']==3229
 assert mix['route']==mix['link']==bridge['route']
 for k,v in mix['fixtures'].items():assert H((P/k).read_bytes())==v
 for n in ('route','link'):assert H((qa/'mixed'/(n+'.bin')).read_bytes())==mix[n]
 for name in ('route.log','link.log','route_show.log','link_show.log','result.json'):
  files['Prove/Mista/'+name]=(qa/'mixed'/name).read_bytes()
 net=js(qa/'link/result.json')
 assert net['raw']==image_hash and net['prior']=='9f4d7c1c1adba9257a759b4d1eddc25683f5b85f0c424dd9449ecf277adaa845'
 assert net['fixture']==H((P/'link303.c').read_bytes()) and net['usb_fixture']==route['fixture']
 assert net['pages']==net['requests']==185 and net['replies']==1173 and net['rows']==803
 assert net['checks']==365018 and net['failures']==0 and net['alloc']==net['freed']==6417
 assert net['scenarios']==dict(pairs=12,mixed=4,fallback=29,enriched=774,warm=140,name_reads=0,missing=1,allocation_fallback=1)
 assert net['guards']==dict(tested=1320,marked=144,heap_names=49)
 for name in ('candidate.log','result.json'):
  files['Prove/LINK/'+name]=(qa/'link'/name).read_bytes()
 log=js(qa/'rows/result.json')
 assert log['candidate']==dict(raw=image_hash,cases=631,checks=158209,bad=0)
 assert log['fixture']==H((P/'native303.c').read_bytes()) and not log['prior']['bad']
 assert js(qa/'audit311.json')['branch_pairs']==576
 assert js(out/'extra.json')=={'raw':image_hash,'tests':dict.fromkeys(['hotcue','panels','controls','journal','utility'],'passed')}
 assert js(V/'journal.json')['raw']==image_hash and js(V/'journal.json')['cases']==2048 and js(V/'journal.json')['passed']
 for key,end in [('arm_check8','RESULT: 260/260'),('verify_arm_gate','RESULT: 18/18'),('arm_shortcut_check','ARM_PANEL_FAILURES 0'),('arm_verify_upd','RESULT: UPD OK')]:
  data=(out/(key+'.log')).read_bytes()
  assert data.decode('utf-8').rstrip().endswith(end)
  files['Prove/'+key+'.log']=data
 cases=['handoff','jump','link','noise','paint_300','retained3','stable','touch','astra_precision/hand4','astra_precision/hold4','astra_precision/pitch4','bpm_renderer199/decimals','phase223_ui/ui','phase223_jog/jog','integration/utility','joint0','integration/hotcue0']
 for case in cases:
  path=V/'analysis'/case/'RESULT.json'
  info=js(path)
  assert info['passed'] and not info.get('failures',0) and any(info.get(k)==image_hash for k in ['actual_candidate_sha256','raw_sha256','candidate_sha256']),case
  files['Prove/ARM/'+case.replace('/','_')+'.json']=path.read_bytes()
 final=dest/'single'
 data=(final/'MAIN_proposed_component.bin').read_bytes()
 assert H(data)==upd_hash and data==(dest/'MAIN_proposed_component.bin').read_bytes()
 evidence=js(final/'MAIN_ONLY.json')
 assert evidence['passed'] and evidence['assertions']==20 and evidence['same_as_full_staging'] and evidence['candidate_sha256']==image_hash and evidence['upd_sha256']==upd_hash
 assert not evidence['flash_executed'] and evidence['panel'] is False
 assert evidence['size']==len(data) and evidence['file']=='XDJ700M.UPD'
 assert (dest/'native_staging.bin').read_bytes()==(final/'native_staging.bin').read_bytes()
 assert H((final/'native_staging.bin').read_bytes())==evidence['staging_sha256']
 full=js(dest/'INDEPENDENT_UPD_AUDIT.json')
 full_native=js(dest/'NATIVE_UPD_PARSER.json')
 assert full_native['passed'] and full_native['assertions']==18 and full_native['candidate_sha256']==image_hash
 assert full_native['staging_sha256']==evidence['staging_sha256'] and full_native['staging_bytes_compared']==8257536
 files['Prove/Full/NATIVE_UPD_PARSER.json']=(dest/'NATIVE_UPD_PARSER.json').read_bytes()
 assert full['candidate_sha256']==image_hash and full['passed'] and full['two_builds_identical'] and full['two_compressions_identical']
 assert full['upd_sha256']==H((dest/'proposed_container.bin').read_bytes())==js(dest/'NEGATIVE.json')['upd_sha256']
 assert len(js(dest/'NEGATIVE.json')['rejected'])==9
 one=js(qa/'standalone311.json')
 assert one['upd']==upd_hash and len(one['rejected'])==7
 assert one['crc16']==13460 and one['raw']==image_hash
 for file in (qa/'audit311.json',qa/'rows/result.json',qa/'rows/candidate.log',qa/'rows/prior.log',qa/'standalone311.json',qa/'source311.json',out/'extra.json',V/'suite.json',V/'journal.json',app.parent/'LAB.json',dest/'INDEPENDENT_UPD_AUDIT.json',dest/'NEGATIVE.json',final/'MAIN_ONLY.json',final/'NATIVE_UPD_PARSER.json',final/'native_loader.log'):
  files['Prove/'+file.name]=file.read_bytes()
 import loop311
 loop311.check()
 loop=js(qa/'loop311.json')
 assert loop['raw']==image_hash and not loop['hardware']
 files['Prove/loop311.json']=(qa/'loop311.json').read_bytes()
 files['CREDITI.md']=(P/'CREDITI.md').read_bytes()
 files.update(finalgate.confirm(image_hash,js(qa/'audit311.json')['base']))
 files['XDJ700M.UPD']=data
 receipt=dict(model='XDJ-700',version='3.11 TEST',source='ARM 3.10 TEST',base_sha256=js(qa/'audit311.json')['base'],application_sha256=image_hash,component='MAIN',file='XDJ700M.UPD',update_sha256=upd_hash,bytes=len(data),sources_sha256=sm['archive'],wheel=js(qa/"wheel/result.json"),replay=js(qa/"replay/result.json"),artist_key=cells,secondary_page=page,hardware_tested=False,installed=False,public_upload=False,browser=log,played=played,metadata=route,link=net,paired_firmware="3.11 TEST on both XDJ-700 players",regressions=cases,integrity=evidence)
 receipt['live_checks']={n:H(b) for n,b in files.items() if n.startswith('Prove/Live/')}
 receipt['cache']=tags['compared']
 receipt['allocation']=guard
 receipt['display']=js(qa/'audit311.json')['display']
 receipt['loop']=loop
 files['RICEVUTA.json']=json.dumps(receipt,indent=2).encode()
 files['SHA256SUMS.txt']=''.join(H(b)+'  '+n+'\n' for n,b in sorted(files.items())).encode()
 return files
def publish():
 files=items()
 dst=release.parent/folder
 archive=release.parent/(folder+'.zip')
 assert not dst.exists() and not archive.exists()
 blob=packed({folder+'/'+k:v for k,v in files.items()})
 def validate(b):
  checkpack(b,{folder+'/'+k:v for k,v in files.items()})
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   assert [n for n in z.namelist() if n.lower().endswith('.upd')]==[folder+'/XDJ700M.UPD']
   for row in z.read(folder+'/SHA256SUMS.txt').decode().splitlines():
    sha,name=row.split('  ',1)
    assert sha==H(z.read(folder+'/'+name))
   return z.read(folder+'/XDJ700M.UPD')
 data=validate(blob)
 checked(data)
 with tempfile.TemporaryDirectory(dir=qa) as tmp:
  tmp=Path(tmp)
  with zipfile.ZipFile(io.BytesIO(blob)) as z:z.extractall(tmp)
  fresh=tmp/folder
  for k,v in files.items():assert (fresh/k).read_bytes()==v
  run(P/'arm_verify_upd.py',O,fresh/'XDJ700M.UPD',app,root/'tools',log='final_readback311')
  assert (out/'final_readback311.log').read_text(encoding='utf-8').rstrip().endswith('RESULT: UPD OK')
 protect()
 for name,content in files.items():
  file=dst/name
  file.parent.mkdir(parents=True,exist_ok=True)
  with file.open('xb') as f:f.write(content)
  assert file.read_bytes()==content
 with archive.open('xb') as f:f.write(blob)
 assert validate(archive.read_bytes())==(dst/'XDJ700M.UPD').read_bytes()
 assert H(archive.read_bytes())==H(blob)
 meta={'zip':archive.name,'sha256':H(blob),'size':len(blob),'files':len(files),'upd':H(data),'raw':H(raw),'hardware':False,'public_upload':False}
 (qa/'DELIVERY.json').write_text(json.dumps(meta,indent=2))
 print(meta)
if __name__=='__main__':
 if 'sources' in sys.argv:build_sources()
 else:publish()
