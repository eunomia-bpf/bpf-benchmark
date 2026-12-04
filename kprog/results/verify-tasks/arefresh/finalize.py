from pathlib import Path
import time,subprocess,json,collections,os,signal
R=Path('/workspaces/kprog-raw/arefresh');ROOT=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-arefresh')
while not (R/'driver.done').exists():
 if not Path('/proc/4136324/cmdline').exists():raise RuntimeError('driver ended before driver.done; inspect driver.log')
 time.sleep(15)
subprocess.run(['python3',str(R/'report.py')],check=True,stdin=subprocess.DEVNULL)
rec=json.loads((R/'records.json').read_text());bad=[k for k,x in rec.items() if x['status']=='generation-error'];ref=[k for k,x in rec.items() if x['status']=='refused'];accepted=[k for k,x in rec.items() if x['status']=='accepted']
subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','arefresh'],check=True,stdin=subprocess.DEVNULL)
text=f'''# Refresh result

Pinned source: {(R/'source-commit.txt').read_text().strip()}.

Finished generation and loading: {len(accepted)} new acceptances, {len(ref)} refusals, {len(bad)} generation errors. Every changed B with a load has one durable verdict. Retained acceptances were generated and loaded zero times. No production change landed. Worktree arefresh was dropped after generation and collection completed.

Exact next step: read programs.tsv and first-refusal-groups.tsv. Assign the generation errors to a new compiler task, starting from kprog/verifier_shaping.py frame_allocation and the recorded generation.log files inside evidence.tar.gz and the generation records under /workspaces/kprog-raw/arefresh/gen/. llc-18 reported a duplicate local value definition in the ordered MIR for post-7Jk1zZ and post-BZEDvA. The remaining refusal groups can be resumed as separate named compiler tasks from their recorded B and logs. Preserve each B's existing verdict.

Generation errors: {', '.join(bad) or 'none'}.

Background generation/load PIDs: none. Raw records, input archives, results and script logs remain under /workspaces/kprog-raw/arefresh/.
'''
(R/'receipt/result.md').write_text(text)
D=ROOT/'kprog/results/verify-tasks/arefresh';D.mkdir(parents=True,exist_ok=True)
import shutil
for p in (R/'receipt').iterdir():shutil.copyfile(p,D/p.name)
(R/'final-message.txt').write_text('Record completed arm64 range and frame refresh\n')
subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','arefresh-final',str(R/'final-message.txt'),*[str(p.relative_to(ROOT)) for p in sorted(D.iterdir()) if p.is_file()]],cwd=ROOT,check=True,stdin=subprocess.DEVNULL)
(R/'finalize.done').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True))
p=Path('/proc/4136325/cmdline')
if p.exists() and b'/arefresh/server.py' in p.read_bytes():os.kill(4136325,signal.SIGTERM)
print('finalized',flush=True)
