from pathlib import Path
import datetime,json,subprocess,os,hashlib,shutil,traceback
R=Path('/workspaces/kprog-raw/xlsframe104');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe104');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe104'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv';B=R/'gen'/KEY/'trusted_x86.bpf.o'
source=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()
state=dict(source=source,outcome='generation running',verdict=None,landed=False,error='')
def persist():
 state['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(R/'pipeline-status.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,name,**kw):
 with (R/(name+'.log')).open('w') as out:
  p=subprocess.Popen(list(map(str,args)),cwd=W if W.exists() else M,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,**kw);(R/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(name+'.exit')).write_text(str(rc)+'\n');return rc
def receipt():
 persist()
 text=f'''Tracee post-LSEu4v: before 0/1 accepted; after on landed source {int(state['landed'])}/1 accepted. Recorded x86 baseline 299/385; other application totals belong to the census.
Candidate {source}: specialize native RSP reloads at proven coordinates. Saved chain: f9773d00f0 and de106dd8e8. These candidates are landed only on a named-request acceptance gain.
Source analysis: P0x74d6 has 33 incoming predecessors; P0x74da has four. Every incoming state has RSP -264. The accessed cells are -264 and -256. Both may hold scalar or map-value tags (analysis bitset 65). The change retains these tags and the exact MOV stack-arm reads and writes; it does not force one incoming tag. Three focused tests pass, including 156 saved-value/tag differential cases. Evidence: stack-evidence.json and native-facts.json in {R}.
Outcome: {state['outcome']}. Candidate verdict: {state['verdict'] or 'none'}. Frames: {state.get('frame','pending')}. Error: {state['error'] or 'none'}. Production landed: {state['landed']}.
Retained B at 86633ed65f remains refused: 16,777,217 processed instructions; budget stop B385653 / P0x5b92; caller 504 B, rounded chain 512 B. Its indexed verdict is unchanged. No retained B is loaded again.
Exact next step: {'Continue the census on landed source.' if state['landed'] else 'Read pipeline-status.json, frames.log, bsame.log, claim.log and summary.log. If the candidate remains refused, map its measured instruction to native P. Before any tag collapse, establish reaching definitions and path conditions for cells -264 and -256; the source may-tag analysis permits both scalar and map-value tags.'}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: this pipeline has finished; no task job remains. Raw evidence: {R}.
'''
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 d=M/'kprog/results/verify-tasks'/TASK;d.mkdir(parents=True,exist_ok=True)
 for n in ['README.md','result.md']:(d/n).write_text(text)
 for n in ['stack_evidence.py','stack-evidence.json','unit.log','pipeline.py','pipeline-status.json','production-message.txt','context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log']:
  p=R/n
  if p.is_file():shutil.copyfile(p,d/n)
 for p in R.glob('*.exit'):shutil.copyfile(p,d/p.name)
 if (B.parent/'gen.json').exists():shutil.copyfile(B.parent/'gen.json',d/'gen.json')
 v=R/'verdicts'/(KEY+'.json')
 if v.exists():shutil.copyfile(v,d/v.name)
 msg=R/'receipt-final-message.txt';msg.write_text('Record Tracee fixed stack-coordinate generation and checker result\n')
 run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(d.iterdir()) if p.is_file()]],'receipt-final')
try:
 persist()
 assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 8-11 python3 kprog/verify/gen.py '+REQ+' /workspaces/kprog-raw/xlsframe104/gen /var/tmp/kprog-tmp/xlsframe104/generation-next 1'],'generate')==0,'generation failed'
 g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';assert g['source_commit']==source,'source identity differs';state['outcome']='generated; comparison pending';persist()
 assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text());persist()
 assert state['frame']['rounded_chain']<=512,'rounded frame chain exceeds 512 B; no load'
 old=Path('/workspaces/kprog-raw/xlsframe101/gen')/KEY/B.name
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
   identity=dict(candidate=source,shared_driver_commit=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),files={})
   for p in [W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',W/'kprog/verify/inner_shapes.py']:identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
   (R/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n');state['outcome']='changed B reserved; first load running';persist()
   env=os.environ.copy();env.update(REQ=REQ,INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
   run(['bash',W/'kprog/verify/run_guest.sh','1',R/'gen',R/'verdicts'],'load',env=env)
   result=json.loads((R/'verdicts'/(KEY+'.json')).read_text());v=result['status'];assert v in ['accepted','refused'],'load has no verdict; retain claim';state['verdict']=v;log=R/'verdicts'/(KEY+'.log.gz')
   assert run(['python3',T/'vindex.py','add',B,context,v,log,TASK],'index-add')==0,'index add failed'
   run(['python3',T/'vlog.py',log],'summary');state['outcome']='changed B '+v+'; one load; indexed'
 if state['verdict']=='accepted':
  assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True
 else:assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 shutil.rmtree('/var/tmp/kprog-tmp/xlsframe104',ignore_errors=True)
except Exception as exc:
 state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
 if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
receipt()
