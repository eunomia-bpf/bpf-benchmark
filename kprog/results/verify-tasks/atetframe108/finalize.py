from pathlib import Path
import subprocess,json,time,shutil,traceback,sys
R=Path('/workspaces/kprog-raw/atetframe108');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=M/'kprog/results/verify-tasks/atetframe108';W=Path('/var/tmp/kprog-worktrees/kprog-atetframe108');D.mkdir(parents=True,exist_ok=True)
def run(args):return subprocess.run([str(a) for a in args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
def emit(state,verdict='pending',landing='No production change landed.',nextstep='Read pipeline-state.json and load-results.json; the running driver compares against atetframe105 B, claims a different B once, and indexes its sole Spark load. The finalizer lands on a named gain or saves and drops the candidate.'):
 accepted=verdict=='accepted' and landing.startswith('Landed')
 pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','pipeline','finalizer'] if (R/(n+'.pid')).exists()}
 text=f'Arm64 post-JJoagQ: {state}.\n\nTetragon named cohort: 0/1 accepted before; {1 if accepted else 0}/1 after at landed source. BCC, Cilium, Katran, OTel and Tracee: 0 named requests each before and after. Fourteen other requests remain for generation after a gained post-JJoagQ verdict lands.\n\n{landing}\n\nCandidate commits:\n'+(R/'candidate-commits.txt').read_text()
 text+='\nNative P0x30 returns process_call_heap (25632-byte value); P0x3c copies x0 to x20. Whole-program native must analysis retains this nonnull origin at P0x3f8 (ldr x19, [x20, #96]) across direct calls and exact frame cells. In retained B at 03c2eab4ed, B94742 stores tag 6 to fp-332, B97012 reloads it with interval 0..4294967295, and B97016 retains a map-value payload from fp-288. B97079 is refused after 1852 processed instructions. The relocation-tag alternative is a scalar half-spill precision loss; the native analysis excludes that origin. Evidence: instruction-evidence.json, source-provenance.json, spill-log-slices.json and retained-source-mapping.json.\n\n'
 text+='The candidate retains the map-value tag at a memory base only when the whole-program native must fact proves a nonnull lookup value. The payload and native operation remain unchanged; unknown, nullable and conflicting origins emit no assignment. Design: kprog/docs/design.md specifies specialization of a faithful interpreter followed by ordinary static checking. Thirty-three focused arm64 tests passed, including five tag tests and ten provenance tests.\n'
 for n in ['comparison.txt','vlog.txt','emitted-frame.json']:
  if (R/n).exists():text+='\n'+n+': '+(R/n).read_text().strip()+'\n'
 text+=f'\nCurrent verdict: {verdict}.\nNext step: {nextstep}\n'
 if state=='pending':text+='\nBackground PIDs: '+json.dumps(pids)+'. Generation started at about 05:34 UTC; generation and the subsequent Spark first load are expected by about 05:45 UTC. Outputs: '+str(R/'pipeline-state.json')+', '+str(R/'load-results.json')+'. Worktree remains '+str(W)+' until the finalizer lands it or saves and drops it.\n'
 for target in [R/'result.md',D/'README.md',D/'result.md',C/'cx/atetframe108/result.md']:target.write_text(text)
 handoff=C/'cx/atetframe107/from-atetframe108.md';handoff.parent.mkdir(parents=True,exist_ok=True);handoff.write_text(text)
 for n in ['candidate-commits.txt','instruction-evidence.json','source-provenance.json','spill-log-slices.json','retained-source-mapping.json','trace.py','tag-tests.log','provenance-tests.log','arm64-tests.log','comparison.txt','load-results.json','vlog.txt','claim.rc','claim.json','pipeline-state.json','pipeline-error.txt','landing.log','worktree-drop.log','native-proof-identity.json','emitted-frame.json','new-refusal-evidence.json','generate.sh','pipeline.py','prepare.py','load.py','collect.py','finalize.py']:
  if (R/n).exists():shutil.copyfile(R/n,D/n)
 paths=[str(p.relative_to(M)) for p in sorted(D.iterdir()) if p.is_file()];mf=R/'receipt-message.txt';mf.write_text('Record arm64 lookup tag preservation and '+state+' verification\n')
 z=run([C/'csub/commit.sh','atetframe108',mf,*paths]);(R/('receipt-'+state+'.log')).write_text(z.stdout+z.stderr);assert z.returncode==0,z.stderr[-1200:]
 h=run(['git','-C',M,'rev-parse','HEAD']).stdout.strip();(R/('receipt-'+state+'.commit')).write_text(h+'\n')
 for target in [R/'result.md',C/'cx/atetframe108/result.md',handoff]:target.write_text(target.read_text()+'\nReceipt commit: '+h+'\n')
if __name__=='__main__':
 try:
  if '--pending' in sys.argv:emit('pending');raise SystemExit(0)
  deadline=time.time()+1800
  while not (R/'pipeline.done').exists() and not (R/'pipeline-error.txt').exists():
   if time.time()>deadline:raise TimeoutError('pipeline deadline; keep reservation and output')
   time.sleep(5)
  z=run(['python3',R/'analyze.py']);(R/'analyze.log').write_text(z.stdout+z.stderr)
  if (R/'instruction-evidence.json').exists():
   new=json.loads((R/'instruction-evidence.json').read_text())
   if 'line_record' in new:
    (R/'new-refusal-evidence.json').write_text(json.dumps(new,indent=2)+'\n')
    shutil.copyfile(D/'instruction-evidence.json',R/'instruction-evidence.json')
  verdict=(R/'pipeline.done').read_text().strip() if (R/'pipeline.done').exists() else 'error';landing='No production change landed.'
  if verdict=='accepted':
   z=run(['bash',C/'wt.sh','land','atetframe108']);(R/'landing.log').write_text(z.stdout+z.stderr)
   if z.returncode==0:landing='Landed '+run(['git','-C',M,'rev-parse','HEAD']).stdout.strip()+'.'
  if not landing.startswith('Landed') and W.exists():
   z=run(['bash',C/'wt.sh','drop','atetframe108']);(R/'worktree-drop.log').write_text(z.stdout+z.stderr)
  nextstep=('Generate the other fourteen Tetragon requests still without retained acceptance, compare with bsame.py and claim each changed B before its sole load.' if landing.startswith('Landed') else 'Read new-refusal-evidence.json, emitted-frame.json, pipeline-state.json and saved candidate chain; address the newly measured first refusal without reloading this indexed B.')
  emit('completed',verdict,landing,nextstep);(R/'finalizer.done').write_text('complete\n')
 except Exception:
  (R/'finalizer-error.txt').write_text(traceback.format_exc());raise
