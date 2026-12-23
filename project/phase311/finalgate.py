"""Candidate-specific final evidence, independent controls and pressure tests."""
from pathlib import Path
import json, hashlib
P=Path(__file__).resolve().parent
W=P.parent
Q=P/'qa'
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE_FILES=['browser/'+x for x in 'simulate.py collect.py resilience.py cycles.c'.split()]+['controls/'+x for x in 'gate.c gateverify.py journal.py'.split()]+['phase/live_phase.py']
EXTERNAL=['tests311/test_grid.py','review311/replay_grid311.py','jump311/verify_jump311.py','jump311/verify_timer.py','jump311/queue_test.c','jump311/jump311.py','jump311/jump311.S','live310/controls/exercise.c','live310/phase/origins.py','live310/phase/live_phase.py']
def confirm(cur,base):
 assert __debug__ and H((Q/'arma/candidate_application.bin').read_bytes())==cur and H((P/'safe/candidate_application.bin').read_bytes())==base
 result={}
 def take(f,name=None):
  data=Path(f).read_bytes()
  key='Prove/Live/'+(name or Path(f).name)
  assert key not in result
  result[key]=data
  return json.loads(data)
 def read(name,src,ok=True):
  data=take(P/src,name+'.json')
  assert data['raw']==cur and data['hardware']==False
  if ok:assert data['passed']
  return data
 def jump(name,expected,fn='RESULT.json'):
  f=W/'jump311'/('qa_'+expected[:16])/fn
  d=take(f,name+'.json')
  assert d['raw_sha256']==expected and d['passed'] and not d['hardware']
  for n,s in d['evidence_sha256'].items():assert H(Path(n).read_bytes())==s,n
  # The private workstation paths are irrelevant to the recipient.
  d.pop('raw',None)
  d['evidence_sha256']={Path(n).name:v for n,v in d['evidence_sha256'].items()}
  result['Prove/Live/'+name+'.json']=json.dumps(d,indent=2).encode()
  return d
 a=jump('Jump310',base)
 b=jump('Jump311',cur)
 assert a['burst_first_and_total']['12']==[8,8] and b['burst_first_and_total']['12']==[8,12] and b['burst_first_and_total']['13']==[8,12]
 assert b['cases']==36 and b['assertions']==100002 and not b['failures'] and b['refill_rounds']==128
 assert len(jump('Timer',cur,'TIMER.json')['rows'])==5
 g=take(W/'tests311/delivery311.json','Grid311.json')
 n=take(W/'tests311/control311.json','Grid310.json')
 assert g['raw']==cur and n['raw']==base and g['passed'] and n['passed'] and not g['partial']
 assert g['fixture']==n['fixture']==H((W/'tests311/test_grid.py').read_bytes())
 assert g['passed_count']==g['total']==38 and not g['errors'] and g['largest_test']==65535
 assert n['cases']['prior_overwrite_True']['wrong_active_replies']==[3,4,5]
 assert n['cases']['prior_overwrite_False']['wrong_active_replies']==[2,3,4]
 for pool in ['True','False']:
  st=g['cases']['retirement_'+pool]
  assert st['accepted']==25 and st['denied']==6 and st['releases']==42
 for key in ['mirror_steps','retire_steps']:assert n['cases']['ordinary'][key]==g['cases']['ordinary'][key]
 r,s=take(Q/'reuse.json')['results']
 assert r['sha256']==base and s['sha256']==cur and r['expected_outcome'] and s['expected_outcome']
 assert r['cases'][0]['late_reads']==389 and len(s['cases'])==6
 assert all(t['passed'] and t['late_reads']==t['premature_release']==0 for t in s['cases'])
 assert read('Gate','controls/gate_report.json')['cases']==72
 assert read('Journal','controls/journal_report.json')['both_record_reads']==4096
 phase=read('Phase','phase/report.json',False)
 assert not phase['review_required'] and phase['prior']==base
 assert all(phase[k]['errors']==0 for k in ('remote','local','display'))
 assert not phase['gridprobe']['stale'] and phase['prior_gridprobe']['stale']
 assert phase['fixture']==H((P/'phase/live_phase.py').read_bytes())
 browser=read('Browser','browser/report.json')
 assert browser['checks']==6541996 and not browser['failures']
 for test in browser['tests'].values():
  src=P/'browser'/test['file']
  assert H(src.read_bytes())==test['sha256'] and take(src)['passed']
 media=read('Media','media_live.json',False)
 assert not media['failed'] and media['completed_requests']==2332 and sum(i['retries'] for i in media['instances'])==56
 rec=read('Recycle','recycle.json',False)['session']
 assert not rec['release_errors'] and not rec['wrong_grid'] and rec['loads']==320
 tr=read('Transport','transport_live.json')
 assert len(tr['results'])==8 and tr['matches_300'] and tr['dsp_length']==445488
 for name,t in tr['results'].items():
  assert t['passed'] and H((Q/'logs'/('live_'+name+'.log')).read_bytes())==t['log']
 assert H((Q/'arma/candidate_application.bin').read_bytes()[0x1300000:])==tr['dsp']
 return result
if __name__=='__main__':
 m=json.loads((Q/'arma/LAB.json').read_text())
 print(len(confirm(m['app'],m['base'])),'verified reports')
