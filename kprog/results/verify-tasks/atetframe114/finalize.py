from pathlib import Path
import subprocess,json,time,sys,shutil,traceback
R=Path('/workspaces/kprog-raw/atetframe114');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe114');D=M/'kprog/results/verify-tasks/atetframe114';candidate='7f38dc1d028714d67d62759f6714d697976259dd'
def run(args):return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
def emit(verdict='pending',landed=None):
 D.mkdir(parents=True,exist_ok=True)
 state=json.loads((R/'pipeline-state.json').read_text()) if (R/'pipeline-state.json').exists() else {}
 nextstep=('Continue the named remaining fifteen requests without retained acceptance, using the landed source and one-load index protocol.' if landed else 'Read pipeline-state.json and the completed generation/first-verdict evidence. If refused, continue at the native instruction mapped in instruction-evidence.json; restore the saved candidate chain for the next change. If generation or the guest is running, consume its existing output; keep the current claim and do not regenerate or reload that B.')
 text=f'''Candidate {candidate}: Preserve proved arm64 arithmetic operand intervals.
Restored e6c24e47de (saved c52bd2a375 chain). Incorporated the arithmetic operand tag retention from 9da16c8dff while retaining context provenance. Source must facts at post-BZEDvA P0x18c prove x20 a nonnull process_call_heap value and x8 in 0..4. The explicit scalar mask 7 is an identity for those values. Native arithmetic and payload semantics remain faithful.
Design sentence: kprog/docs/design.md specifies a once-verified, faithful ISA interpreter specialized to target native code, followed by the standard static checker.
42 focused committed-source tests passed: 11 arithmetic operand cases, 5 context tags, 10 provenance, 6 spill storage, 5 zero paths, 1 lifetime, 4 induction. A supplemental full-width pointer/index spill case also passed (12-case operand-spill-tests.log).
Current verdict: {verdict}. Pipeline state: {state.get('state','unknown')}.
Production landing: {landed or 'none; candidate source retained until generation and first verdict finish'}.
Tetragon named request post-BZEDvA accepted before 0/1, after {1 if landed else 0}/1 on landed source. BCC, Cilium, Katran, OTel and Tracee have zero named requests, before and after. Other fifteen retain their recorded verdicts; census totals await a landed gain.
Generation process alone has the 6 GB limit. The Spark guest has 16 GiB. bsame.py compares the retained B from atetframe110. A same comparison stops before loading; vindex claims 0 retained and 3 busy stop, 1 reserved permits the first load, and each actual verdict is indexed once with its verification source commit.
Raw evidence: /workspaces/kprog-raw/atetframe114/.
Next step: {nextstep}
'''
 for n in ['comparison.txt','vlog.txt']:
  if (R/n).exists():text+='\n'+n+': '+(R/n).read_text().strip()+'\n'
 for n in ['generate.pid','pipeline.pid','finalizer.pid','server.pid']:
  if (R/n).exists():text+=n+': '+(R/n).read_text().strip()+'\n'
 if verdict=='pending':text+='Expected completion: generation and first Spark verdict within 25 minutes of launch; generate.rc, pipeline.done, results/atetframe114-001/ and load-results.json are the output markers.\n'
 text+='Blockers: none recorded.\n'
 (D/'README.md').write_text(text);(D/'result.md').write_text(text);(C/'cx/atetframe114/result.md').write_text(text);(R/'result.md').write_text(text)
 (C/'cx/atetframe113/atetframe114-handoff.md').write_text(text)
 names=['native-context-facts.json','candidate-commit.txt','comparison.txt','claim.json','claim.rc','BZEDvA.context.json','load-results.json','vlog.txt','instruction-evidence.json','emitted-frame.json','pipeline-state.json','generate.sh','pipeline.py','prepare.py','collect.py','load.py','server.py','analyze.py','finalize.py','operand-spill-test.py']
 names += [p.name for p in R.glob('*tests.log')]
 for n in names:
  if (R/n).exists():shutil.copyfile(R/n,D/n)
 for p in (R/'results/atetframe114-001').glob('*'):
  if p.suffix in ('.json','.gz'):shutil.copyfile(p,D/p.name)
 paths=[str(p.relative_to(M)) for p in D.iterdir() if p.is_file()]
 msg=R/('receipt-'+verdict+'-message.txt');msg.write_text('Record arm64 Tetragon arithmetic operand facts and '+verdict+' verification\n')
 z=run(['bash',C/'csub/commit.sh','atetframe114',msg,*paths]);(R/('receipt-'+verdict+'-commit.log')).write_text(z.stdout+z.stderr);assert z.returncode==0,z.stderr[-1500:]
 commit=run(['git','-C',M,'rev-parse','HEAD']).stdout.strip();(R/('receipt-'+verdict+'.commit')).write_text(commit+'\n');(C/'cx/atetframe114/result.md').write_text(text+'\nReceipt commit: '+commit+'\n')
if __name__=='__main__':
 try:
  if '--pending' in sys.argv:emit();raise SystemExit(0)
  deadline=time.time()+1600
  while not (R/'pipeline.done').exists() and not (R/'pipeline-error.txt').exists():
   if time.time()>deadline:
    emit('pending');raise SystemExit(0)
   time.sleep(5)
  verdict=(R/'pipeline.done').read_text().strip() if (R/'pipeline.done').exists() else 'error'
  if (R/'load-results.json').exists():
   z=run(['python3',R/'analyze.py']);(R/'analyze.log').write_text(z.stdout+z.stderr);assert z.returncode==0,z.stderr[-1200:]
  landed=None
  if verdict=='accepted':
   z=run(['bash',C/'wt.sh','land','atetframe114']);(R/'landing.log').write_text(z.stdout+z.stderr)
   if z.returncode==0:landed=run(['git','-C',M,'rev-parse','HEAD']).stdout.strip()
  if not landed and W.exists():
   # A generation timeout leaves live source and process paths for continuation.
   if (R/'generate.rc').exists():
    z=run(['bash',C/'wt.sh','drop','atetframe114']);(R/'worktree-drop.log').write_text(z.stdout+z.stderr);assert z.returncode==0,z.stderr[-1200:]
  emit(verdict,landed);(R/'finalizer.done').write_text('complete\n')
 except Exception:
  (R/'finalizer-error.txt').write_text(traceback.format_exc());raise
