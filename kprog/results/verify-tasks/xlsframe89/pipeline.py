from pathlib import Path
import datetime,json,subprocess,os,shutil,hashlib,traceback
R=Path('/workspaces/kprog-raw/xlsframe89'); W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe89'); M=Path('/workspaces/repository')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator'); T=C/'tools'; TASK='xlsframe89'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'; SOURCE='a654d6a846'; B=R/'gen'/KEY/'trusted_x86.bpf.o'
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
 nextstep=('Continue census on landed source.' if state['landed'] else
  'Read pipeline-status.json, generate.exit, gen/'+KEY+'/gen.json, frames.log, bsame.log and summary.log. Complete only missing work, retaining indexed verdicts. On refusal map the first B instruction to P and inspect zero-test snapshot counts and rounded frames before another lowering change. Restore candidate '+SOURCE+' from the saved chain when needed.')
 text=f'''Candidate {SOURCE}: Preserve zero-tested private spill identities across control flow; includes saved fe79f859db spill-layout chain.
Named request: Tracee post-LSEu4v. Before 0 accepted / 1 refused; after {int(state['landed'])} accepted / {int(not state['landed'])} refused on landed source. Application totals belong to the census.
Outcome: {state['outcome']}. Candidate verdict: {state['verdict'] or 'pending'}. Landed: {state['landed']}. Error: {state['error'] or 'none'}.
B at fe79f859db refused at B239373/P0x365d, processed 34145. P stores byte 0x12 at rcx+rax+0x89. B185112 reloads an alias discriminator from scalar-array offset 456 as an unconstrained u32; B185113 takes its zero arm and clears saved pointer metadata. B239040 reloads the saved stack payload as scalar; its tag is zero. The index retains 137..32136. Rounded frame chain: 544 B (512+32). This evidence does not establish a genuine P semantic defect.
The new candidate retains full-width snapshots for zero-tested reloads through copies and low-byte masks. Runtime values, branches and source accesses stay the same. Focused checks pass: 14 discriminator, 15 numeric spill, 14 frame-root, 4 integrated layout; undeclared integer input stays unproved.
Raw output: {R}. Verification driver identity is captured before any load. Generation alone has the 6 GB limit.
Exact next step: {nextstep}
Blockers: {'none' if state['landed'] else state['error'] or 'no landed acceptance gain'}.
'''
 if not final:
  text+='Background pipeline PID '+(R/'pipeline.pid').read_text().strip()+'. Generation PID '+((R/'generate.pid').read_text().strip() if (R/'generate.pid').exists() else 'see generate.pid')+'. Expected completion around 2026-12-06T14:10Z.\n'
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 dest=M/'kprog/results/verify-tasks'/TASK;dest.mkdir(parents=True,exist_ok=True)
 (dest/'README.md').write_text('# Zero-tested private spill identities\n\n'+text)
 names=['result.md','pipeline.py','pipeline-status.json','instruction-evidence.json','unit_checks.py','unit-checks.json','root_checks.py','root-checks.json','discriminator_checks.py','discriminator-checks.json','layout_checks.py','layout-checks.json','production-message.txt','context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log']
 for p in [R/n for n in names]+list(R.glob('*.exit')):
  if p.is_file():shutil.copyfile(p,dest/p.name)
 if (B.parent/'gen.json').is_file():shutil.copyfile(B.parent/'gen.json',dest/'gen.json')
 if (R/'verdicts').exists():
  for p in (R/'verdicts').iterdir():
   if p.is_file():shutil.copyfile(p,dest/p.name)
 msg=R/('receipt-final-message.txt' if final else 'receipt-start-message.txt');msg.write_text('Record zero-tested spill '+('outcome' if final else 'dispatch')+' and instruction evidence\n')
 return run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],'receipt-final' if final else 'receipt-start')

if __name__=='__main__':
 try:
  persist()
  assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe89/gen /var/tmp/kprog-tmp/xlsframe89/generation 1'],'generate')==0,'generation failed'
  g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B';state['source']=g['source_commit'];state['outcome']='generated; comparison pending';persist()
  assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed';state['frame']=json.loads((R/'frames.log').read_text())
  old=Path('/workspaces/kprog-raw/xlsframe87/gen')/KEY/B.name
  assert run(['python3',T/'bsame.py',old,B],'bsame')==0,'comparison failed'
  context=R/'context.json';shutil.copyfile('/workspaces/kprog-raw/xlsframe87/context.json',context)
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
  if state['verdict']=='accepted':
   assert run(['bash',C/'wt.sh','land',TASK],'land')==0,'landing failed';state['landed']=True
  else:
   assert run(['bash',C/'wt.sh','drop',TASK],'drop')==0,'save/drop failed'
 except Exception as exc:
  state.update(outcome='pipeline stopped',error=str(exc));(R/'pipeline-error.log').write_text(traceback.format_exc())
  if W.exists():run(['bash',C/'wt.sh','drop',TASK],'drop-error')
 receipt(True)
