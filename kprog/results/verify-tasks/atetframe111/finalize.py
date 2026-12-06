from pathlib import Path
import subprocess,json,time,shutil,traceback,datetime,sys
R=Path('/workspaces/kprog-raw/atetframe111');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=M/'kprog/results/verify-tasks/atetframe111';W=Path('/var/tmp/kprog-worktrees/kprog-atetframe111');D.mkdir(parents=True,exist_ok=True)
COMMIT='9da16c8dff2b5093a02a4799f3809790f437ac93'
def run(args):return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
def emit(stage,verdict='pending',landing=None):
 gained=bool(landing)
 jobs={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','pipeline','finalizer','server'] if (R/(n+'.pid')).exists()}
 nextstep=('Generate the fourteen remaining named Tetragon requests without a retained acceptance from landed source; compare each with its latest retained B, then claim and load only different unindexed B once.' if gained else 'Read pipeline-state.json and the completed first-verdict evidence. If refused, continue at the measured native instruction from instruction-evidence.json; preserve this indexed verdict and restore the saved candidate chain for a new change.')
 text=f'''Arm64 Tetragon post-JJoagQ: {stage}.

Candidate {COMMIT}: Preserve proven arm64 lookup tags at native arithmetic operands.
Restores the saved frame chain ending f080b97745 and extends proven lookup-tag retention from memory bases to register operands, including P0x140 (add x8, x20, x8, lsl #3). Source must analysis supplies the existing nonnull lookup tag; payloads, helper arguments and native arithmetic are unchanged. Unknown, nullable and conflicting origins receive no assignment. Design: faithful interpreter specialization followed by ordinary static checking (kprog/docs/design.md).

37 focused tests passed: 19 provenance/tag tests and 18 spill-storage, lifetime, stack-range and induction tests. Generation alone has the 6 GB limit. The Spark guest uses 16 GiB. The driver compares against retained B at f080b97745 with bsame.py and claims only a different B. Retained/busy claims stop before loading. Each actual load is indexed once with the verification source commit.

Tetragon named request: accepted before 0/1; accepted after at landed source {1 if gained else 0}/1. BCC, Cilium, Katran, OTel and Tracee: zero named requests each, before and after. Other fourteen Tetragon requests retain their recorded verdicts; application census totals are unchanged until a landed gain is counted.

Current verdict: {verdict}.
{('Landed '+landing+'.') if gained else 'No production change landed.'}
Prior B at f080b97745 retains refusal at B874 after 3,700 processed instructions; prior B at 03c2eab4ed retains refusal after 1,852 processed instructions.

Next step: {nextstep}
Raw records: {R}/. Result paths: pipeline-state.json, load-results.json, vlog.txt, instruction-evidence.json.
'''
 for n in ['comparison.txt','vlog.txt','pipeline-error.txt','finalizer-error.txt']:
  if (R/n).exists():text+='\n'+n+': '+(R/n).read_text()[:1800]+'\n'
 if stage=='pending':
  eta=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=20)).strftime('%Y-%m-%d %H:%M UTC')
  text+=f'\nBackground PIDs: {json.dumps(jobs)}. Expected completion by about {eta}; the finalizer records the completed verdict and lands on gain, otherwise saves and drops the worktree. Worktree: {W}. The driver writes the relay request at spark-relay/req/atetframe111-1.sh and the Spark worker PID at /home/yunwei37/kprog-verify/atetframe111/worker.pid.\n'
 else:text+='\nNo session wait remains. See pipeline-state.json for completion details and worktree-drop.log or landing.log for cleanup.\n'
 for p in [R/'result.md',D/'README.md',D/'result.md',C/'cx/atetframe111/result.md']:p.write_text(text)
 note=f'\nUpdate from atetframe111 ({stage}): candidate {COMMIT} extends f080b97745 lookup-tag retention to native register operands as well as memory bases. Source must facts guard each identity tag assignment. 37 focused tests pass. post-JJoagQ verdict: {verdict}; '+('landed '+landing if gained else 'not landed')+'. Details: '+str(C/'cx/atetframe111/result.md')+'.\n'
 p=C/'cx/atetframe110/result.md';old=p.read_text() if p.exists() else ''
 marker='\nUpdate from atetframe111 ('
 if marker in old:old=old.split(marker,1)[0]
 p.write_text(old+note)
 for n in ['tag-provenance-tests.log','frame-tests.log','production-message.txt','generate.sh','pipeline.py','prepare.py','load.py','collect.py','finalize.py','analyze.py','comparison.txt','load-results.json','vlog.txt','claim.rc','claim.json','pipeline-state.json','pipeline-error.txt','emitted-frame.json','instruction-evidence.json','native-proof-identity.json','landing.log','worktree-drop.log']:
  if (R/n).exists():shutil.copyfile(R/n,D/n)
 paths=[str(p.relative_to(M)) for p in sorted(D.iterdir()) if p.is_file()]
 mf=R/'receipt-message.txt';mf.write_text('Record arm64 arithmetic lookup tag '+stage+' verification\n')
 z=run([C/'csub/commit.sh','atetframe111',mf,*paths]);(R/('receipt-'+stage+'.log')).write_text(z.stdout+z.stderr)
 assert z.returncode==0,z.stderr[-1200:]
 h=run(['git','-C',M,'rev-parse','HEAD']).stdout.strip();(R/('receipt-'+stage+'.commit')).write_text(h+'\n')
 for p in [R/'result.md',C/'cx/atetframe111/result.md']:p.write_text(p.read_text()+'\nReceipt commit: '+h+'\n')
if __name__=='__main__':
 try:
  if '--pending' in sys.argv:emit('pending');raise SystemExit(0)
  deadline=time.time()+1700
  while not (R/'pipeline.done').exists() and not (R/'pipeline-error.txt').exists():
   if time.time()>deadline:raise TimeoutError('pipeline deadline; preserve reservation and running job paths')
   time.sleep(5)
  verdict=(R/'pipeline.done').read_text().strip() if (R/'pipeline.done').exists() else 'error'
  if (R/'load-results.json').exists():
   z=run(['python3',R/'analyze.py']);(R/'analyze.log').write_text(z.stdout+z.stderr)
   assert z.returncode==0,z.stderr[-1200:]
  landing=None
  if verdict=='accepted':
   z=run(['bash',C/'wt.sh','land','atetframe111']);(R/'landing.log').write_text(z.stdout+z.stderr)
   if z.returncode==0:landing=run(['git','-C',M,'rev-parse','HEAD']).stdout.strip()
  if not landing and W.exists():
   z=run(['bash',C/'wt.sh','drop','atetframe111']);(R/'worktree-drop.log').write_text(z.stdout+z.stderr)
   assert z.returncode==0,z.stderr[-1200:]
  emit('completed',verdict,landing);(R/'finalizer.done').write_text('complete\n')
 except Exception:
  (R/'finalizer-error.txt').write_text(traceback.format_exc());raise
