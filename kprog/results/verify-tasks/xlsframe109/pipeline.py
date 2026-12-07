from pathlib import Path
import datetime,json,subprocess,os,hashlib,shutil,traceback
R=Path('/workspaces/kprog-raw/xlsframe109');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe109');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe109'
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

 text=f'''Whole-run regions: P0x1654 7,576,211 visits (45.158%), P0x3f34 3,816,318 (22.747%), P0x4911 2,273,830 (13.553%). B194870/P0x349a has 16,198 visits and 37 explicit arrivals; copy-count intervals and saved-stack states differ. Full evidence: instruction-evidence.json.
Tracee post-LSEu4v: before 0/1 accepted; after on landed source {int(state['landed'])}/1 accepted. Recorded x86 baseline 299/385; full application totals belong to the census.
Candidate {source}: fixed-stack reads sample the saved cell tag once and preserve the original full-width filter; the saved counted-copy candidate is retained. Ordered recovered reads, writes, first-zero exit and native count remain. Eleven focused tests pass, including 735 byte-copy comparisons covering zero and maximum bounds, faults and overlap.
Outcome: {state['outcome']}. Candidate verdict: {state['verdict'] or 'none'}. Frame: {state.get('frame','pending')}. Error: {state['error'] or 'none'}. Production landed: {state['landed']}.
Previous B at d9ad69347a remains refused at B232421, 16,777,217 processed instructions, frame 504 B, rounded chain 512 B. Its load is not repeated.
Exact next step: {'Continue the census on landed source.' if state['landed'] else 'Read summary.log and map this candidate first refusal to native P using its retained BTF and source. If at the processing limit, diagnose the newly generated B once and change only the measured instruction region. Do not repeat the indexed load.'}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: pipeline finished; no generation or load job remains. Raw evidence: {R}.
'''
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 d=M/'kprog/results/verify-tasks'/TASK;d.mkdir(parents=True,exist_ok=True)
 for n in ['README.md','result.md']:(d/n).write_text(text)
 names=['instruction-evidence.json','diagnostic-summary.json','grouped-visits.json','analyze.py','analyze.log','analyze.exit','analyze-corrected.log','analyze-corrected.exit','fixed-tests.log','byte-tests.log','word-tests.log','pipeline.py','pipeline-status.json','production-message.txt','context.json','unit.log','byte-copy-unit.log','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log','generate.exit','frames.exit','bsame.exit','claim.exit','load.exit','index-add.exit','land.exit','drop.exit']
 for n in names:
  p=R/n
  if p.is_file():shutil.copyfile(p,d/n)
 if (B.parent/'gen.json').exists():shutil.copyfile(B.parent/'gen.json',d/'gen.json')
 v=R/'verdicts'/(KEY+'.json')
 if v.exists():shutil.copyfile(v,d/v.name)
 msg=R/'receipt-final-message.txt';msg.write_text('Record fixed-stack tag lowering and Tracee checker result\n')
 run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(d.iterdir()) if p.is_file()]],'receipt-final')

try:
 persist()
 assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-15 python3 kprog/verify/gen.py '+REQ+' /workspaces/kprog-raw/xlsframe109/gen /var/tmp/kprog-tmp/xlsframe109/generation 1'],'generate')==0,'generation failed'
 g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';assert g['source_commit']==source,'source identity differs';state['outcome']='generated; comparison pending';persist()
 assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text());persist()
 assert state['frame']['rounded_chain']<=512,'rounded frame chain exceeds 512 B; no load'
 old=Path('/workspaces/kprog-raw/xlsframe106/gen')/KEY/B.name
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
  assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True;state['landed_source']=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()
 else:assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 shutil.rmtree('/var/tmp/kprog-tmp/xlsframe109',ignore_errors=True)
except Exception as exc:
 state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
 if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
receipt()
