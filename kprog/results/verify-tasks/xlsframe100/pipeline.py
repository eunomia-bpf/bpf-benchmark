from pathlib import Path
import datetime,json,subprocess,os,hashlib,shutil,traceback
R=Path('/workspaces/kprog-raw/xlsframe100');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe100');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe100'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv';B=R/'gen2'/KEY/'trusted_x86.bpf.o'
state=dict(source='cb8811f95a',restored='5131cb7012',outcome='generation dispatched',verdict=None,landed=False,error='')
def persist():
 state['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(R/'pipeline-status.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,name,**kw):
 with (R/(name+'.log')).open('w') as out:
  p=subprocess.Popen(list(map(str,args)),cwd=W if W.exists() else M,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,**kw);(R/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(name+'.exit')).write_text(str(rc)+'\n');return rc
def receipt():
 persist()
 details=(R/'analysis.md').read_text() if (R/'analysis.md').exists() else 'Grouped diagnostic results remain in raw output.'
 nextstep=('Continue the census on landed source.' if state['landed'] else 'Read pipeline-status.json, frames.log, bsame.log, claim.log and summary.log. If there is a new refusal, inspect its first instruction against native P using candidate cb8811f95a. Keep all earlier indexed verdicts. Continue only this still-refused request; compare the next B before a claim and load only a newly reserved B once.')
 text=f"""Tracee post-LSEu4v: before 0/1 accepted; after on landed source {int(state['landed'])}/1 accepted. Recorded x86 baseline 299/385; whole-application totals belong to the census.
Candidate cb8811f95a proves an existing native length clamp along predecessor paths, following source reconstruction 5131cb7012 of saved 73e8f7449c and f47f805798. Source memory order, recovered faults, scalar operations, and residual tails are preserved. Four focused tests pass. Rendering changes word-copy numeric iterators from two to three and removes native P0x419f's ordinary backedge.
Outcome: {state['outcome']}. Candidate verdict: {state['verdict'] or 'none'}. Error: {state['error'] or 'none'}. Frames: {state.get('frame','generation pending')}. Production landing: {state['landed']}.
Retained B at f47f805798 remains refused at B202006, processed 16777217, caller 504 B, rounded chain 512 B. Its indexed verdict is unchanged. Counters and state text are distinct retained diagnostic runs of that B. No old B is reloaded.
{details}
Exact next step: {nextstep}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: this pipeline has finished; no task job remains. Raw evidence: {R}.
"""
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 dest=M/'kprog/results/verify-tasks'/TASK;dest.mkdir(parents=True,exist_ok=True);(dest/'README.md').write_text(text);(dest/'result.md').write_text(text)
 names=['cross-entry-commit.log','cross-entry-message.txt','pipeline.py','pipeline-status.json','result.md','unit.log','production-message.txt','production-commit.log','restore-commit.log','context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log','render-evidence.json','analysis.md']
 for p in [R/n for n in names]+list(R.glob('*.exit')):
  if p.is_file():shutil.copyfile(p,dest/p.name)
 if (B.parent/'gen.json').is_file():shutil.copyfile(B.parent/'gen.json',dest/'gen.json')
 if (R/'verdicts'/(KEY+'.json')).is_file():shutil.copyfile(R/'verdicts'/(KEY+'.json'),dest/(KEY+'.json'))
 msg=R/'receipt-final-message.txt';msg.write_text('Record Tracee predecessor-clamp generation and static-checker result\n')
 rc=run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],'receipt-final')
 if rc: (R/'receipt-error.txt').write_text('Receipt commit exit '+str(rc)+'\n')

try:
 persist()
 assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 8-11 python3 kprog/verify/gen.py '+REQ+' /workspaces/kprog-raw/xlsframe100/gen /var/tmp/kprog-tmp/xlsframe100/generation2 1'],'generate')==0,'generation failed'
 g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';state['source']=g['source_commit'];state['outcome']='generated; comparison pending';persist()
 assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text());persist()
 assert state['frame']['rounded_chain']<=512,'rounded frame chain exceeds 512 B; no load'
 old=Path('/workspaces/kprog-raw/xlsframe97/gen')/KEY/B.name
 assert run(['python3',T/'bsame.py',old,B],'bsame')==0,'comparison failed'
 context=R/'context.json';shutil.copyfile('/workspaces/kprog-raw/xlsframe93/context.json',context)
 if (R/'bsame.log').read_text().startswith('same'):
  assert run(['python3',T/'vindex.py','lookup',B,context],'lookup')==0,'lookup failed';entry=json.loads((R/'lookup.log').read_text());state['verdict']=entry['verdict'];state['outcome']='same B; retained verdict; zero loads'
  if entry.get('log'):run(['python3',T/'vlog.py',entry['log']],'summary')
 else:
  rc=run(['python3',T/'vindex.py','claim',B,context,TASK],'claim')
  if rc==0:
   entry=json.loads((R/'claim.log').read_text());state['verdict']=entry['verdict'];state['outcome']='retained verdict; zero loads'
   if entry.get('log'):run(['python3',T/'vlog.py',entry['log']],'summary')
  elif rc==3:state['outcome']='busy claim; zero loads'
  elif rc!=1:raise RuntimeError('claim error')
  else:
   identity=dict(candidate=state['source'],candidate_driver_commit=state['source'],shared_driver_commit=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),files={})
   for p in [W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',W/'kprog/verify/inner_shapes.py']:
    identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
   (R/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n');state['outcome']='changed B reserved; first load running';persist()
   env=os.environ.copy();env.update(REQ=REQ,INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
   run(['bash',W/'kprog/verify/run_guest.sh','1',R/'gen2',R/'verdicts'],'load',env=env)
   result=json.loads((R/'verdicts'/(KEY+'.json')).read_text());v=result['status'];assert v in ['accepted','refused'],'load has no verdict; retain claim';state['verdict']=v;log=R/'verdicts'/(KEY+'.log.gz')
   assert run(['python3',T/'vindex.py','add',B,context,v,log,TASK],'index-add')==0,'index add failed'
   run(['python3',T/'vlog.py',log],'summary');state['outcome']='changed B '+v+'; one load; indexed'
 if state['verdict']=='accepted' and state['frame']['rounded_chain']<=512:
  assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True
 else:assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 shutil.rmtree('/var/tmp/kprog-tmp/xlsframe100',ignore_errors=True)
except Exception as exc:
 state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
 if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
receipt()
