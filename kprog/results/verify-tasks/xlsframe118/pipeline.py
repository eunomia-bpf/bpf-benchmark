from pathlib import Path
import datetime, hashlib, json, os, shutil, subprocess, traceback
R=Path('/workspaces/kprog-raw/xlsframe118');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe118');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe118'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv';B=R/'gen'/KEY/'trusted_x86.bpf.o';OLD=Path('/workspaces/kprog-raw/xlsframe117/gen')/KEY/B.name
source=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()
state=dict(source=source,outcome='generation running',verdict=None,landed=False,error='')
def persist():
 state['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(R/'pipeline-status.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,name,**kwargs):
 with (R/(name+'.log')).open('w') as out:
  p=subprocess.Popen(list(map(str,args)),cwd=W if W.exists() else M,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,**kwargs);(R/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(name+'.exit')).write_text(str(rc)+'\n');return rc
try:
 persist()
 assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-15 python3 kprog/verify/gen.py '+REQ+' '+str(R/'gen')+' /var/tmp/kprog-tmp/xlsframe118/generation 1'],'generate')==0,'generation failed'
 g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','generation produced no B';assert g['source_commit']==source,'source identity differs'
 state['outcome']='generated; source attribution and frame analysis pending';persist()
 assert run(['python3',R/'render_source.py'],'render-source')==0,'source reconstruction failed'
 assert run(['python3',R/'map_source.py'],'map-source')==0,'source mapping failed'
 assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed'
 state['frame']=json.loads((R/'frames.log').read_text());persist();assert state['frame']['rounded_chain']<=512,'rounded chain exceeds 512 B; no load'
 assert run(['python3',T/'bsame.py',OLD,B],'bsame')==0,'comparison failed'
 context=R/'context.json'
 if (R/'bsame.log').read_text().startswith('same'):
  assert run(['python3',T/'vindex.py','lookup',B,context],'lookup')==0,'lookup failed'
  v=json.loads((R/'lookup.log').read_text());state.update(verdict=v['verdict'],outcome='same B; retained verdict; zero loads')
  if v.get('log'):run(['python3',T/'vlog.py',v['log']],'summary')
 else:
  rc=run(['python3',T/'vindex.py','claim',B,context,TASK],'claim')
  if rc==0:
   v=json.loads((R/'claim.log').read_text());state.update(verdict=v['verdict'],outcome='retained verdict; zero loads')
   if v.get('log'):run(['python3',T/'vlog.py',v['log']],'summary')
  elif rc==3:state['outcome']='busy claim; zero loads'
  elif rc!=1:raise RuntimeError('claim context/index error')
  else:
   identity=dict(candidate=source,shared_driver_commit=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),files={})
   for p in [W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',W/'kprog/verify/inner_shapes.py']:identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
   (R/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n');state['outcome']='changed B reserved; first load running';persist()
   env=os.environ.copy();env.update(REQ=REQ,INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='12-15')
   run(['bash',R/'diagnostic/run.sh'],'load',env=env)
   v=json.loads((R/'diagnostic/verdicts'/(KEY+'.json')).read_text());assert v['status'] in ['accepted','refused'],'no checker verdict; retain claim';state['verdict']=v['status'];log=R/'diagnostic/verdicts'/(KEY+'.log.gz')
   assert run(['python3',T/'vindex.py','add',B,context,v['status'],log,TASK],'index-add')==0,'index add failed'
   run(['python3',T/'vlog.py',log],'summary');state['outcome']='changed B '+v['status']+'; one load; indexed'
   assert run(['python3',R/'visits_summary.py'],'visits-summary')==0,'visit summary failed'
 if state['verdict']=='accepted':
  assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True;state['landed_source']=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()
 else:assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 shutil.rmtree('/var/tmp/kprog-tmp/xlsframe118')
except Exception as exc:
 state['error']=str(exc);state['outcome']='pipeline stopped';(R/'pipeline-error.log').write_text(traceback.format_exc())
 if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
persist()
next_step='Continue the census on landed source.' if state['landed'] else 'Read pipeline-status.json, frames.log, bsame.log, summary.log and visit-summary.json. Compare P0x1654 and P0x349a with 8804541b47 (5302200 and 9670). If refused, inspect the next live native value at the leading head using this first load. If rounded chain exceeds 512 B, reduce the measured frame before any load. No indexed B is reloaded.'
text=f'''Tracee post-LSEu4v: before 0/1 accepted; after on landed source {int(state['landed'])}/1 accepted. Recorded x86 baseline 299/385; full application counts belong to the census.
Candidate {source}: continue 8804541b47 and serialize the proven nonzero native request through two byte cells before restoring its low-word alias and subtracting one for the copy bound. Preserve zero path, flags, byte memory operations, tags and native exits.
15 fixed-stack and byte/word-copy tests pass; the new emitted-fragment test preserves all 4095 nonzero request aliases.
Outcome: {state['outcome']}. Verdict: {state['verdict'] or 'none'}. Frame: {state.get('frame','none')}. Production landed: {state['landed']}. Error: {state['error'] or 'none'}.
B at 57d02b036a: refused, 16777217 processed; P0x1654 visits 7766698; P0x349a head 15926. B at 8804541b47: refused, 16777217 processed; P0x1654 visits 5302200; P0x349a head 9670; 504 B frame, rounded chain 512 B. Both indexed verdicts retained without reload.
Instruction evidence: head B195512/P0x349a has five scalar R7 forms among 12 retained states. Retained reaching definitions include native R8D mask P0x25c3/B193784, P0x26e8/B198445, request P0x24b5/B190534 and copy early exits B187337/B193960. These are records in the rotating state window; visit totals come from the independent counter table.
Exact next step: {next_step}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: pipeline finished; no task job remains. Raw evidence: {R}.
'''
(R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
d=M/'kprog/results/verify-tasks'/TASK;d.mkdir(parents=True,exist_ok=True)
for name in ['README.md','result.md']:(d/name).write_text(text)
for name in ['pipeline.py','pipeline-status.json','production-message.txt','head-state-forms.json','r7-reaching-definitions.json','instruction-evidence.json','native-window.txt','count-tests.log','source-tests.log','copy-tests.log','render_source.py','map_source.py','visits_summary.py','visit-summary.json','render-source.json','map-source.log','context.json','verification-source-identity.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','generate.exit','load.exit','pipeline-error.log','land.log','drop.log','drop-error.log']:
 p=R/name
 if p.is_file():shutil.copyfile(p,d/name)
if (B.parent/'gen.json').is_file():shutil.copyfile(B.parent/'gen.json',d/'gen.json')
if (R/'diagnostic/verdicts'/(KEY+'.json')).is_file():shutil.copyfile(R/'diagnostic/verdicts'/(KEY+'.json'),d/(KEY+'.json'))
msg=R/'receipt-final-message.txt';msg.write_text('Record bounded native request lowering and Tracee checker result\n')
rc=run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(d.iterdir()) if p.is_file()]],'receipt-final')
(R/'finish.exit').write_text(str(rc)+'\n')
