from pathlib import Path
import subprocess,json,shutil,os,signal,re
R=Path('/workspaces/kprog-raw/aframe159');W=Path('/var/tmp/kprog-worktrees/kprog-aframe159');M=Path('/workspaces/repository')
request='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY';candidate=(R/'source-commit.txt').read_text().strip()
def run(args,name,cwd=None):
 with (R/name).open('w') as f:
  p=subprocess.run(args,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
 p.check_returncode()
summary=(R/'verdict-summary.txt').read_text().strip() if (R/'verdict-summary.txt').exists() else ''
retained=json.loads((R/'claim.json').read_text()) if (R/'claim.json').exists() else {}
if (R/'load-summary.json').exists(): verdict=json.loads((R/'load-summary.json').read_text())['result']['status']
elif (R/'claim.rc').exists() and (R/'claim.rc').read_text().strip()=='0': verdict=retained.get('verdict','unknown')
else: verdict='pending'
if verdict=='refused' and summary:
 run(['python3',str(R/'map_b.py')],'map-b.log')
 run(['python3',str(R/'map_source.py')],'map-source.log')
steps='Inspect the new refusal instruction in instruction-evidence.json and its P mapping in source-map.json; if it reaches the processing limit, take its one diagnostic and measure the remaining state distinctions before another representation change.'
if verdict=='accepted': steps='Refresh the coordinator census with this landed acceptance; retain this B verdict without another generation or load.'
if verdict=='pending': steps='Resolve the retained or busy claim in claim.json before any load; retain the recorded bytecode comparison.'
action='land' if verdict=='accepted' else 'drop'
run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',action,'aframe159'],'worktree-'+action+'.log')
accepted=1 if verdict=='accepted' else 0
text=f'''aframe159: destination-local arm64 packed-tag updates

Request: {request} (Tracee).
Candidate {candidate}: dynamic packed-tag writes select a fixed-offset metadata word before reading or writing it. Unrelated metadata words are untouched; all four-bit tags, sibling nibbles and native byte operations are preserved. The restored ff404ae5c7 chain is included in the candidate.

Host tag checks passed for 15 capacities (8..1024 bytes), all 16 tag values, sibling preservation, untouched metadata words and layout boundaries: 28,416 updates and 1,740,672 sibling reads. Tests extract the production macros; only the BPF-specific zero-mask assembly is expressed as equivalent C for the host.

Candidate verdict: {verdict}. {summary}
The executable comparison and indexed claim are retained in bsame.txt and claim.json. A changed B reserved by this call received one ordinary guest load. A retained or busy claim receives zero new loads. Generation used the task worktree under a 6 GiB process limit; guest validation used no such limit. Verification source: {candidate}.

Tracee named cohort before: 0 accepted / 1 refused; after: {accepted} accepted / {1-accepted} refused{'; candidate pending' if verdict=='pending' else ''}. Other applications: zero generations and zero loads. Full application totals remain with the coordinator census. Prior indexed verdicts remain attached to their B and generating commits.

Worktree action: {action}. {'The candidate landed.' if action=='land' else 'The candidate was saved and dropped; no production change landed.'} Raw logs, object, context, scripts and archives remain at {R}/. The generation and load jobs have finished. No task worktree remains.

Exact next step: {steps}
'''
(R/'result.md').write_text(text)
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe159');(C/'result.md').write_text(text)
dest=M/'kprog/results/verify-tasks/aframe159';dest.mkdir(parents=True,exist_ok=True);(dest/'README.md').write_text(text)
paths=[str((dest/'README.md').relative_to(M))]
for name in ('tag-checks.json','check_tags.py','check_tags.c','production-message.txt','bsame.txt','claim.json','claim.rc','context.json','source-commit.txt','verify-source-commit.txt','instruction-evidence.json','source-map.json','load-summary.json','verdict-summary.txt','index-add.json'):
 if (R/name).exists():shutil.copyfile(R/name,dest/name);paths.append(str((dest/name).relative_to(M)))
gen=R/'gen'/request/'gen.json'
if gen.exists():shutil.copyfile(gen,dest/'generation.json');paths.append(str((dest/'generation.json').relative_to(M)))
(R/'receipt-message.txt').write_text('Record destination-local arm64 packed-tag validation\n')
run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe159',str(R/'receipt-message.txt'),*paths],'receipt-commit.log',str(M))
(R/'finalize.done').write_text('verdict recorded; worktree cleaned; receipt committed\n')
pidfile=R/'load-server.pid'
if pidfile.exists():
 pid=int(pidfile.read_text());cmd=Path('/proc')/str(pid)/'cmdline'
 if cmd.exists() and str(R/'load-server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
