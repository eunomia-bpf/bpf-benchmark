from pathlib import Path
import datetime,json,subprocess,os,shutil,hashlib,traceback
R=Path('/workspaces/kprog-raw/xlsframe87');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe87');M=Path('/workspaces/repository')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');T=C/'tools';TASK='xlsframe87'
KEY='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
SOURCE='fe79f859db';B=R/'gen'/KEY/'trusted_x86.bpf.o'
state=dict(source=SOURCE,outcome='generation dispatched',verdict=None,landed=False,error='',P='0x8f8',before=dict(tracee=dict(accepted=0,refused=1)))
def run(args,name,**kw):
 with (R/(name+'.log')).open('w') as out:
  p=subprocess.Popen(list(map(str,args)),cwd=W if W.exists() else M,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,**kw)
  (R/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(name+'.exit')).write_text(str(rc)+'\n');return rc

def receipt(final=False):
 state['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 (R/'pipeline-status.json').write_text(json.dumps(state,indent=2)+'\n')
 nextstep=('Continue the census on landed source.' if state['landed'] else
  'Read pipeline-status.json, generate.exit, gen/'+KEY+'/gen.json, frames.log, bsame.log and summary.log. Complete only a missing step; reuse indexed verdicts. If refused, map its first B instruction to P and check the new frame and discriminator counts before the next lowering change. Restore candidate '+SOURCE+' from the saved worktree chain when needed.')
 text=f'''Candidate {SOURCE}: Preserve low-byte frame discriminators across control-flow edges; includes saved e9cb255977 private spill-layout chain.
Named request: Tracee post-LSEu4v. Before 0 accepted / 1 refused; after {int(state['landed'])} accepted / {int(not state['landed'])} refused. Full application counts belong to the census.
Outcome: {state['outcome']}. Candidate verdict: {state['verdict'] or 'pending'}. Landed: {state['landed']}. Error: {state['error'] or 'none'}.
Retained B at e9cb255977 refused at B86117/P0x8f8, processed 4948. P instruction: movzx eax,BYTE PTR [rax+0x40]. Its zero tag is stored at B83570 in scalar-array offset 32 and reloaded at B85812 with range 0..2^32-1. B86113 masks it, B86114 can take STACK tag 4, and B86117 adds the unbounded R6 to the arena pointer. Rounded frame chain is 544 B (512+32). This diagnostic establishes no genuine P semantic defect.
The candidate follows low-byte discriminator copies and masks across CFG edges, preserves their existing full-width frame snapshots, and clears caller-saved facts at calls. Source values and runtime branches remain as written. No new runtime checks. Focused checks: 8 CFG discriminator, 4 integrated layout, 15 numeric spill, 14 frame-root cases pass, and an undeclared integer input remains unproved.
Source and checker evidence: instruction-evidence.json; new verification-source-identity.json records exact driver commits and hashes before a load. Generation uses the task worktree and a 6 GB limit; guest loads run outside that limit.
Raw output: {R}.
Exact next step: {nextstep}
Blockers: {'none' if state['landed'] else state['error'] or 'no landed acceptance gain'}.
'''
 if not final:
  text+='Background pipeline PID '+(R/'pipeline.pid').read_text().strip()+'. Generation PID '+(R/'generate.pid').read_text().strip()+'. Expected completion around 2026-12-06T13:18Z.\n'
 (R/'result.md').write_text(text);(C/'cx'/TASK/'result.md').write_text(text)
 dest=M/'kprog/results/verify-tasks'/TASK;dest.mkdir(parents=True,exist_ok=True)
 (dest/'README.md').write_text('# Frame discriminator propagation\n\n'+text)
 names=['result.md','pipeline.py','pipeline-status.json','instruction-evidence.json','evidence.py','unit_checks.py','unit-checks.json','root_checks.py','root-checks.json','discriminator_checks.py','discriminator-checks.json','layout_checks.py','layout-checks.json','production-message.txt','context.json','frames.log','bsame.log','claim.log','lookup.log','index-add.log','summary.log','verification-source-identity.json','land.log','drop.log']
 for p in [R/n for n in names]+list(R.glob('*.exit')):
  if p.is_file():shutil.copyfile(p,dest/p.name)
 if (B.parent/'gen.json').is_file():shutil.copyfile(B.parent/'gen.json',dest/'gen.json')
 for p in (R/'verdicts').glob('*') if (R/'verdicts').exists() else []:
  if p.is_file():shutil.copyfile(p,dest/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record frame discriminator propagation '+('outcome' if final else 'dispatch')+'\n')
 return run(['bash',C/'csub/commit.sh',TASK,msg,*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],'receipt-final' if final else 'receipt-start')

if __name__=='__main__':
 try:
  assert run(['bash','-c','ulimit -v 6291456; exec taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe87/gen /var/tmp/kprog-tmp/xlsframe87/generation 1'],'generate')==0,'generation failed'
  g=json.loads((B.parent/'gen.json').read_text());assert g['status']=='generated','no generated B'
  state['source']=g['source_commit']
  assert run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',B],'frames')==0,'frame analysis failed'
  state['frame']=json.loads((R/'frames.log').read_text())
  old=Path('/workspaces/kprog-raw/xlsframe86/gen-v3')/KEY/B.name
  assert run(['python3',T/'bsame.py',old,B],'bsame')==0,'comparison failed'
  context=R/'context.json';shutil.copyfile('/workspaces/kprog-raw/xlsframe86/context.json',context)
  if (R/'bsame.log').read_text().startswith('same'):
   assert run(['python3',T/'vindex.py','lookup',B,context],'lookup')==0,'lookup failed'
   entry=json.loads((R/'lookup.log').read_text());state['verdict']=entry['verdict'];state['outcome']='same B; retained verdict; zero loads'
   if entry.get('log'):run(['python3',T/'vlog.py',entry['log']],'summary')
  else:
   rc=run(['python3',T/'vindex.py','claim',B,context,TASK],'claim')
   if rc==0:
    entry=json.loads((R/'claim.log').read_text());state['verdict']=entry['verdict'];state['outcome']='retained verdict; zero loads'
    if entry.get('log'):run(['python3',T/'vlog.py',entry['log']],'summary')
   elif rc==3:state['outcome']='busy claim; zero loads'
   elif rc!=1:raise RuntimeError('claim error')
   else:
    identity=dict(candidate=state['source'],driver_commit=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True).strip(),files={})
    for p in [W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',W/'kprog/verify/inner_shapes.py']:
     identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
    (R/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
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
