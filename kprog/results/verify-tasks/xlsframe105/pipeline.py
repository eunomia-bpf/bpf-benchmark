from pathlib import Path
import datetime,json,subprocess,os,hashlib,shutil,traceback
R=Path('/workspaces/kprog-raw/xlsframe105');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe105');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe105'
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
 evidence=R/'instruction-evidence.json'
 if evidence.exists():
  ev=json.loads(evidence.read_text());ev['candidate_verdict']=state['verdict'];ev['candidate_landed']=state['landed'];ev['candidate_outcome']=state['outcome'];evidence.write_text(json.dumps(ev,indent=2)+'\n')
 text=f'''Tracee post-LSEu4v: before 0/1 accepted; after on landed source {int(state['landed'])}/1 accepted. Recorded x86 baseline 299/385; application totals belong to the census.
Candidate {source}: specialize the saved-cell allocation test at an agreed, aligned RSP coordinate. Saved values and scalar/map-value tag alternatives remain. Five focused tests pass, including 96 comparisons with the original saved-cell reader and 156 register-value/tag comparisons.
Outcome: {state['outcome']}. Candidate verdict: {state['verdict'] or 'none'}. Frames: {state.get('frame','pending')}. Error: {state['error'] or 'none'}. Production landed: {state['landed']}.
Retained B at 66ab8949cc remains refused: 16,777,217 processed instructions; stop B304536 maps to P0x49d5, native ADD of masked offset to the buffer-map pointer. Caller 504 B; rounded chain 512 B. Its indexed verdict is unchanged.
The one diagnostic capture of that retained B has 568403 instruction records. B304597 has 978 visits and B304598 has 944 visits in VerifierLoopShaping.h's byte-copy iterator; the fused native copy starts at P0x49eb. The two native reload cells retain may-tags 65. Direct-CFG MOV-definition candidates for -264 are P0x5025/P0x5076; for -256, P0x165c, with ten intervening calls listed separately.
Exact next step: {'Continue the census on landed source.' if state['landed'] else 'Read pipeline-status.json and the new verdict. If refused, map its first stop and specialize the measured VerifierLoopShaping.h byte-copy iterator while preserving native reads, stores, first-zero exit and count. The retained capture locates iteration-state growth; never force saved scalar/map-value tags.'}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: pipeline finished; no generation or load job remains. Raw evidence: {R}.
'''
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 d=M/'kprog/results/verify-tasks'/TASK;d.mkdir(parents=True,exist_ok=True)
 for n in ['README.md','result.md']:(d/n).write_text(text)
 names=['pipeline.py','pipeline-status.json','production-message.txt','context.json','unit.log','word-copy-unit.log','reaching_stores.py','reaching-stores.json','slot-stores.json','instruction-evidence.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log','generate.exit','frames.exit','bsame.exit','claim.exit','load.exit','index-add.exit','land.exit','drop.exit']
 for n in names:
  p=R/n
  if p.is_file():shutil.copyfile(p,d/n)
 for n in ['analyze.py','histogram.json','run.sh','analyze.log','sample_states.py','state-samples.json','sample-states.log']:
  p=R/'diagnostic'/n
  if p.is_file():shutil.copyfile(p,d/('diagnostic-'+n))
 if (B.parent/'gen.json').exists():shutil.copyfile(B.parent/'gen.json',d/'gen.json')
 v=R/'verdicts'/(KEY+'.json')
 if v.exists():shutil.copyfile(v,d/v.name)
 msg=R/'receipt-final-message.txt';msg.write_text('Record fixed stack allocation specialization and Tracee checker result\n')
 run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(d.iterdir()) if p.is_file()]],'receipt-final')

try:
 persist()
 assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-15 python3 kprog/verify/gen.py '+REQ+' /workspaces/kprog-raw/xlsframe105/gen /var/tmp/kprog-tmp/xlsframe105/generation 1'],'generate')==0,'generation failed'
 g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';assert g['source_commit']==source,'source identity differs';state['outcome']='generated; comparison pending';persist()
 assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text());persist()
 assert state['frame']['rounded_chain']<=512,'rounded frame chain exceeds 512 B; no load'
 old=Path('/workspaces/kprog-raw/xlsframe104/gen')/KEY/B.name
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
   env=os.environ.copy();env.update(REQ=REQ,INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='12-15')
   run(['bash',W/'kprog/verify/run_guest.sh','1',R/'gen',R/'verdicts'],'load',env=env)
   result=json.loads((R/'verdicts'/(KEY+'.json')).read_text());v=result['status'];assert v in ['accepted','refused'],'load has no verdict; retain claim';state['verdict']=v;log=R/'verdicts'/(KEY+'.log.gz')
   assert run(['python3',T/'vindex.py','add',B,context,v,log,TASK],'index-add')==0,'index add failed'
   run(['python3',T/'vlog.py',log],'summary');state['outcome']='changed B '+v+'; one load; indexed'
 if state['verdict']=='accepted':
  assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True
 else:assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 shutil.rmtree('/var/tmp/kprog-tmp/xlsframe105',ignore_errors=True)
except Exception as exc:
 state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
 if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
receipt()
