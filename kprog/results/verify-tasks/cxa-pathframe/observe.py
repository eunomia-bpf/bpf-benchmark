"""Observe the prepared shared-count AArch64 representation serially."""
import csv,hashlib,json,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
ROOT=Path('/workspaces/repository'); RAW=Path('/workspaces/kprog-raw/cxa-pathloop'); OUT=Path('/workspaces/kprog-raw/cxa-pathframe')

def record(**item):
 with (OUT/'progress.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')

def main():
 rows=list(csv.reader((RAW/'requests.tsv').open(),delimiter='\t'))
 frames={r['request']:r for r in json.loads((OUT/'frames.json').read_text())}
 landed=None
 for row in rows:
  key=row[0]+'-'+row[2]; directory=RAW/'gen'/key
  if frames[key]['combined_bytes']>512:
   record(stage='frame above 512 bytes',request=key,frame=frames[key]);continue
  context=json.loads((OUT/(key+'.context.json')).read_text());obj=directory/'trusted_arm64.bpf.o'
  claimed=vindex.claim(obj,context,'cxa-pathloop')
  record(stage='claim',request=key,detail=claimed)
  if claimed.get('match'):status,log=claimed['verdict'],claimed['log']
  elif claimed.get('claimed'):
   request=OUT/(row[2]+'.tsv');request.write_text('\t'.join(row)+'\n')
   inner=OUT/'inner';inner.mkdir(exist_ok=True);(inner/(key+'.json')).write_text(json.dumps(context['inner_shapes'])+'\n')
   target=OUT/('verdicts-'+row[2]);env=dict(os.environ,REQ=str(request),INNER=str(inner),CPUS='8-9',VCPUS='2',MEM='16G')
   record(stage='first load',request=key,source=json.loads((directory/'gen.json').read_text())['source_commit'],verification_source=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip())
   with (OUT/(row[2]+'.guest.log')).open('w') as f:
    subprocess.run([str(ROOT/'kprog/verify/run_guest_arm64.sh'),'1',str(RAW/'gen'),str(target)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
   result=json.loads((target/(key+'.json')).read_text());status=result['status'];log=str(target/(key+'.log.gz'))
   vindex.add(obj,context,status,log,'cxa-pathloop')
  else:
   record(stage='claim deferred',request=key);continue
  record(stage='observation',request=key,status=status,log=log)
  if status!='accepted':continue
  work=Path('/var/tmp/kprog-worktrees/kprog-cxa-pathloop')
  if landed is None and work.exists():
   with (OUT/'land.log').open('w') as f:
    p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-pathloop'],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
   if p.returncode==0:landed=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
  if landed is None:
   record(stage='accepted representation retained; source landing pending',request=key);continue
  cohort=list(csv.reader(Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(),delimiter='\t'))
  indexed=list(csv.DictReader(vindex.INDEX.open(),delimiter='\t'));art=json.loads((directory/'artifacts.json').read_text());associations=[]
  for twin in cohort:
   if twin[3]!=row[3] or Path(twin[4]).read_bytes()!=Path(row[4]).read_bytes():continue
   twin_key=twin[0]+'-'+twin[2];prior=[r for r in indexed if r['request']==twin_key]
   if not prior:continue
   ref=json.loads(prior[-1]['context']);candidate=vindex.request_context(twin,art,context['verify_b_sha256'],ref['inner_shapes'],ref['globals'])
   if vindex.load_inputs(candidate)!=vindex.load_inputs(context):continue
   vindex.add(obj,candidate,'accepted',log,'cxa-pathloop');associations.append(twin_key)
  record(stage='associated',landed_commit=landed,requests=associations)
 record(stage='serial observations complete',landed_commit=landed)

if __name__=='__main__':main()
