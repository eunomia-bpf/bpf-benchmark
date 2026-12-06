from pathlib import Path
import datetime,json,subprocess,os,shutil,hashlib,traceback
R=Path('/workspaces/kprog-raw/xlsframe92'); W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe92'); M=Path('/workspaces/repository')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator'); T=C/'tools'; TASK='xlsframe92'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'; SOURCE='06793ca298'; B=R/'gen'/KEY/'trusted_x86.bpf.o'
state=dict(source=SOURCE,outcome='generation dispatched',verdict=None,landed=False,error='',before={'tracee':{'accepted':0,'refused':1}})
def persist():
 state['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(R/'pipeline-status.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,name,**kw):
 with (R/(name+'.log')).open('w') as out:
  p=subprocess.Popen(list(map(str,args)),cwd=W if W.exists() else M,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,**kw)
  (R/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(name+'.exit')).write_text(str(rc)+'\n');return rc

def receipt(final=False):
 persist()
 if state['landed']:
  nextstep='Continue the census on landed source; preserve the indexed acceptance.'
 elif final:
  nextstep='Read pipeline-status.json and summarize summary.log with vlog.py. Preserve every indexed verdict. On refusal map its first instruction and inspect frame demand before the next lowering change. Restore candidate 06793ca298 from the saved commit in a fresh task worktree if needed.'
 else:
  nextstep='After pipeline completion read pipeline-status.json, frames.log, bsame.log, claim.log and summary.log. Finish only missing steps; do not repeat a claim or load. This pipeline lands a named acceptance with rounded chain <=512 B, otherwise saves and drops its task worktree.'
 text=f"""Candidate 06793ca298: Retain discriminator identity through private spill chains; includes the saved 0ca2f63939 scalar-layout chain.
Named request: Tracee post-LSEu4v (x86_kvm_corpus_20261201_143829_608812-post-LSEu4v).
Before Tracee: 0 accepted / 1 refused. After on landed source: {int(state['landed'])} accepted / {int(not state['landed'])} refused. Candidate verdict: {state['verdict'] or 'pending'}. Application totals belong to the census.
Outcome: {state['outcome']}. Landed: {state['landed']}. Error: {state['error'] or 'none'}.
B at 0ca2f63939 refused at B474765/P0x778e (inc BYTE PTR [r13+0x0]), processed 1366997. Rounded frame chain: 544 B (512+32). Its single load was indexed by xlsframe90; this task summarized the saved log with vlog.py and did not reclaim or reload it.
The source tag flows from array offset376 at B310646 through fp-272 and fp-264. B474334 takes tag 1; B474540 reloads an unconstrained tag and B474542 takes tag 4. B474765 reaches stack-base plus event-data pointer addition. Instruction evidence establishes a lowering representation issue and no genuine source semantic defect.
The candidate follows discriminator demand through canonical private spill stores and loads, and protects demanded full-width snapshots during narrowing. Four targeted spill/narrowing checks pass; the saved subsets pass: numeric 15, frame-root 14, discriminator 14, integrated layout 4. Missing declaration stays unproved. Source values and branches are unchanged.
Raw output: {R}. Generation alone has the 6 GB limit. New B is compared with the retained B before any permitted first load; load driver identity is recorded. Candidate frame: {state.get('frame','pending')}.
Exact next step: {nextstep}
Blockers: {'none' if state['landed'] else state['error'] or 'no landed acceptance gain'}.
"""
 if not final:
  pids=[]
  for name in ['pipeline','generate']:
   path=R/(name+'.pid')
   if path.exists():pids.append(name+' PID '+path.read_text().strip())
  text+='Background: '+', '.join(pids)+'. Generation is expected about 16 minutes after dispatch, then comparison, frame analysis and any permitted first load. See pipeline-status.json timestamp. Worktree TTL: 3 hours from creation around 14:27 UTC.\n'
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 dest=M/'kprog/results/verify-tasks'/TASK;dest.mkdir(parents=True,exist_ok=True)
 (dest/'README.md').write_text('# Private spill discriminator preservation\n\n'+text)
 names=['result.md','pipeline.py','pipeline-status.json','instruction-evidence.json','btf-context.json','source-instruction.json','refusal-context.json','tag-store-context.json','upstream-tag-context.json','helper-tag-context.json','unit_checks.py','unit-checks.json','root_checks.py','root-checks.json','discriminator_checks.py','discriminator-checks.json','layout_checks.py','layout-checks.json','spill_demand_checks.py','spill-demand-checks.json','production-message.txt','context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log','pipeline.pid','generate.pid']
 for p in [R/n for n in names]+list(R.glob('*.exit')):
  if p.is_file():shutil.copyfile(p,dest/p.name)
 if (B.parent/'gen.json').is_file():shutil.copyfile(B.parent/'gen.json',dest/'gen.json')
 if (R/'verdicts').exists():
  for p in (R/'verdicts').iterdir():
   if p.is_file():shutil.copyfile(p,dest/p.name)
 msg=R/('receipt-final-message.txt' if final else 'receipt-start-message.txt');msg.write_text('Record private spill discriminator '+('outcome' if final else 'dispatch')+' and instruction evidence\n')
 return run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],'receipt-final' if final else 'receipt-start')

if __name__=='__main__':
 try:
  persist()
  assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe92/gen /var/tmp/kprog-tmp/xlsframe92/generation 1'],'generate')==0,'generation failed'
  g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';state['source']=g['source_commit'];state['outcome']='generated; comparison pending';persist()
  assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text())
  old=Path('/workspaces/kprog-raw/xlsframe90/gen')/KEY/B.name
  assert run(['python3',T/'bsame.py',old,B],'bsame')==0,'comparison failed'
  context=R/'context.json';shutil.copyfile('/workspaces/kprog-raw/xlsframe90/context.json',context)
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
    identity=dict(candidate=state['source'],driver_commit=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),files={})
    for p in [W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',W/'kprog/verify/inner_shapes.py']:
     identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
    (R/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    state['outcome']='changed B reserved; first load running';persist()
    env=os.environ.copy();env.update(REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv',INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
    run(['bash',W/'kprog/verify/run_guest.sh','1',R/'gen',R/'verdicts'],'load',env=env)
    result=json.loads((R/'verdicts'/(KEY+'.json')).read_text());v=result['status'];assert v in ['accepted','refused'],'load has no verdict; retain claim'
    state['verdict']=v;log=R/'verdicts'/(KEY+'.log.gz')
    assert run(['python3',T/'vindex.py','add',B,context,v,log,TASK],'index-add')==0,'index add failed'
    run(['python3',T/'vlog.py',log],'summary');state['outcome']='changed B '+v+'; one load; indexed'
  if state['verdict']=='accepted' and state['frame']['rounded_chain']<=512:
   assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True
  else:
   if state['verdict']=='accepted': state['outcome']+='; frame chain above 512 B; candidate saved'
   assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 except Exception as exc:
  state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
  if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
 receipt(True)
