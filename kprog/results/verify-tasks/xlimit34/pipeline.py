import datetime,hashlib,json,os,subprocess,traceback
from pathlib import Path
R=Path('/workspaces/kprog-raw/xlimit34');W=Path('/var/tmp/kprog-worktrees/kprog-xlimit34');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
def run(a,**kw):return subprocess.run(a,stdin=subprocess.DEVNULL,capture_output=True,text=True,**kw)
def save():(R/'candidate-state.json').write_text(json.dumps(state,indent=2))
state=dict(task='xlimit34',post='post-g3rXmG',started=datetime.datetime.now(datetime.timezone.utc).isoformat(),phase='generation')
try:
 state['source_commit']=run(['git','-C',str(W),'rev-parse','HEAD']).stdout.strip();save()
 assert (R/'generate.exit').read_text().strip()=='0', 'generation failed'
 state['phase']='analysis';save()
 key=(R/'requests.tsv').read_text().split('\t')[0]+'-post-g3rXmG';obj=R/'gen'/key/'trusted_x86.bpf.o';old=dict(object='/workspaces/kprog-raw/xlimit32/dispatch-bounded-gen/'+key+'/trusted_x86.bpf.o',log='/workspaces/kprog-raw/xlimit32/dispatch-bounded-verdicts/'+key+'.log.gz')
 p=run(['python3',str(R/'analyze-frames.py')]);state['frame_analysis_rc']=p.returncode;state['frame_analysis']=p.stdout;assert p.returncode==0,p.stderr
 state['frames']=json.loads((R/'frame-evidence.json').read_text());assert state['frames']['rounded_chain'] <= 512, 'stack chain exceeds 512 bytes'
 state['object']=str(obj);state['context']='/workspaces/kprog-raw/xcensus22/contexts/'+key+'.json';state['phase']='comparison'
 p=run(['python3',str(T/'bsame.py'),old['object'],str(obj)]);state['bsame']=p.stdout.strip();assert p.returncode==0,p.stderr
 if p.stdout.startswith('same '):state.update(phase='complete',status='refused',mode='same-retained',log=old['log']);save()
 else:
  p=run(['python3',str(T/'vindex.py'),'claim',str(obj),state['context'],'xlimit34']);state.update(claim_rc=p.returncode,claim_stdout=p.stdout,claim_stderr=p.stderr);save()
  if p.returncode==0:state.update(phase='complete',status='retained',mode='index-reuse');save()
  elif p.returncode==3:state.update(phase='deferred',status='claimed-elsewhere');save()
  else:
   assert p.returncode==1,'index context error';state['phase']='load';save()
   assert run(['bash','-c','ulimit -v']).stdout.strip()=='unlimited'
   paths=[W/'kprog/verify/run_guest.sh',Path('/workspaces/repository/kprog/verify/verify_guest.py'),Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')]
   (R/'candidate-load-identity.json').write_text(json.dumps(dict(verify_commit=state['source_commit'],guest_helper_commit=run(['git','-C','/workspaces/repository','rev-parse','HEAD']).stdout.strip(),virtual_memory_limit='unlimited',files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
   env=dict(os.environ,REQ=str(R/'requests.tsv'),CPUS='8-19',MEM='16G',VCPUS='3')
   with (R/'candidate-guest.log').open('w') as log:p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'1',str(R/'gen'),str(R/'candidate-verdicts')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env=env)
   state['guest_rc']=p.returncode;verdict=json.loads((R/'candidate-verdicts'/(key+'.json')).read_text());state.update(loader=verdict,status=verdict['status'],log=str(R/'candidate-verdicts'/(key+'.log.gz')));save()
   assert state['status'] in ('accepted','refused'),'load ended without a verdict'
   p=run(['python3',str(T/'vindex.py'),'add',str(obj),state['context'],state['status'],state['log'],'xlimit34']);state.update(add_rc=p.returncode,add_stdout=p.stdout,add_stderr=p.stderr);assert p.returncode==0,p.stderr
   state['phase']='complete';save()
except BaseException as e:
 state.update(phase='error',error=str(e));save();traceback.print_exc();raise
finally:
 state['updated']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
print(json.dumps({k:state[k] for k in ['phase','status','bsame','source_commit'] if k in state}),flush=True)
