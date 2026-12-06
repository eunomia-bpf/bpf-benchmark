from pathlib import Path
import datetime,json,subprocess,os,hashlib,shutil,traceback
R=Path('/workspaces/kprog-raw/xlsframe96');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe96');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe96'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv';B=R/'gen'/KEY/'trusted_x86.bpf.o'
state=dict(source='d724e528c4',restored='d724e528c4',outcome='generation dispatched',verdict=None,landed=False,error='')
def persist():
 state['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(R/'pipeline-status.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,name,**kw):
 with (R/(name+'.log')).open('w') as out:
  p=subprocess.Popen(list(map(str,args)),cwd=W if W.exists() else M,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,**kw);(R/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(name+'.exit')).write_text(str(rc)+'\n');return rc
def receipt():
 persist()
 nextstep=('Continue the census on landed source.' if state['landed'] else 'Restore saved d724e528c4 on current master. Read frames.log and summary.log, map the first refused instruction, and reduce the measured frame demand to a rounded chain <=512 B before generating a changed candidate. Preserve every indexed verdict; do not reload this B.')
 text=f"""Candidate d724e528c4 restores 6c7433821d private-spill discriminator identity and 2762fc0c72 counted native word copies. Production landing: {state['landed']}.
Named request: Tracee {KEY}.
Before Tracee: 0 accepted / 1 refused. After on landed source: {int(state['landed'])} accepted / {int(not state['landed'])} refused. Candidate verdict: {state['verdict'] or 'none'}. Application totals remain with the census.
Outcome: {state['outcome']}. Error: {state['error'] or 'none'}. Frame: {state.get('frame','not generated')}.
Checks: 3 focused cases pass, including 16384 rendered-C differential cases across lengths 0..4095 and four overlapping-buffer offsets; 518 recovered-load-fault cases. Unproved entries, strides and bounds preserve the original lowering. Native memory accesses, arithmetic, comparisons, tails and fault dispatch remain in order. The native length clamp proves the loop has no 32-bit offset wrap.
The prior B at 06793ca298 retains its refusal at B568275/P0x4831, processed 16777217, rounded frame chain 544 B. No prior B was reloaded.
Raw output: {R}. Generation alone uses a 6 GB limit. bsame and indexed claim precede any first load. Verification driver identity is recorded for any load.
Exact next step: {nextstep}
Blockers: {'none' if state['landed'] else state['error'] or 'no landed acceptance gain; rounded-frame target pending generated evidence'}.
Background: no task job remains after this pipeline finishes.
"""
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 dest=M/'kprog/results/verify-tasks'/TASK;dest.mkdir(parents=True,exist_ok=True);(dest/'README.md').write_text('# Counted native word-copy lowering\n\n'+text)
 names=['pipeline.py','pipeline-status.json','result.md','unit.log','production-message.txt','production-commit.log','restore.log','context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log','render-evidence.json','instruction-evidence.json']
 for p in [R/n for n in names]+list(R.glob('*.exit')):
  if p.is_file():shutil.copyfile(p,dest/p.name)
 if (B.parent/'gen.json').is_file():shutil.copyfile(B.parent/'gen.json',dest/'gen.json')
 if (R/'verdicts'/(KEY+'.json')).is_file():shutil.copyfile(R/'verdicts'/(KEY+'.json'),dest/(KEY+'.json'))
 msg=R/'receipt-final-message.txt';msg.write_text('Record counted word-copy generation and static-checker outcome\n')
 run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],'receipt-final')
try:
 persist()
 assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 8-11 python3 kprog/verify/gen.py '+REQ+' /workspaces/kprog-raw/xlsframe96/gen /var/tmp/kprog-tmp/xlsframe96/generation 1'],'generate')==0,'generation failed'
 g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';state['source']=g['source_commit'];state['outcome']='generated; comparison pending';persist()
 assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text());persist()
 old=Path('/workspaces/kprog-raw/xlsframe92/gen')/KEY/B.name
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
   run(['bash',W/'kprog/verify/run_guest.sh','1',R/'gen',R/'verdicts'],'load',env=env)
   result=json.loads((R/'verdicts'/(KEY+'.json')).read_text());v=result['status'];assert v in ['accepted','refused'],'load has no verdict; retain claim';state['verdict']=v;log=R/'verdicts'/(KEY+'.log.gz')
   assert run(['python3',T/'vindex.py','add',B,context,v,log,TASK],'index-add')==0,'index add failed'
   run(['python3',T/'vlog.py',log],'summary');state['outcome']='changed B '+v+'; one load; indexed'
 if state['verdict']=='accepted' and state['frame']['rounded_chain']<=512:
  assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True
 else:assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 shutil.rmtree('/var/tmp/kprog-tmp/xlsframe96',ignore_errors=True)
except Exception as exc:
 state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
 if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
receipt()
