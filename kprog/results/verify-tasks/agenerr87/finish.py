from pathlib import Path
import json,subprocess,re,shutil,datetime,traceback
R=Path('/workspaces/kprog-raw/agenerr87');W=Path('/var/tmp/kprog-worktrees/kprog-agenerr87');M=Path('/workspaces/repository');D=M/'kprog/results/verify-tasks/agenerr87';T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
def run(args,cwd=None):
 p=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stdout+p.stderr;return p.stdout
try:
 rec=json.loads((R/'records.json').read_text());x=next(iter(rec.values()));assert x['status'] in ('accepted','refused','load-error'),x['status']
 source=(R/'source-commit.txt').read_text().strip();status=x['status'];summary='';cutoff='unknown';processed='unknown'
 if x.get('log'):
  summary=run(['python3',T/'vlog.py',x['log']]);(R/'vlog-summary.txt').write_text(summary)
  hit=re.search(r'\t(B[0-9-]+)\t.*\tprocessed=([0-9-]+)',summary)
  if hit:cutoff,processed=hit.groups()
 after=3 if status=='accepted' else 2
 if status=='accepted':
  nextstep='Complete: post-xKDiTz gained acceptance; coordinator census incorporates the landed source.'
 else:nextstep=f'Restore saved production {source}; inspect {cutoff} and its DWARF/native location for post-xKDiTz at processed={processed}. Preserve this indexed verdict; generate and first-load only a changed B.'
 details=f'\n\nFinal verification: B at {source} is {status}; processed={processed}; first refusal instruction={cutoff}. bsame: {x.get("comparison")}. Shared-index claim status={x.get("claim_rc")}; mode={x.get("mode")}. Tracee named cohort 2/3 -> {after}/3; post-xKDiTz 0/1 -> {int(status=="accepted")}/1. Verification source commit {x["verify_commit"]}. One generated B, one comparison, one claim and at most one changed-B load; retained requests were not regenerated or reloaded.\n\nNext: {nextstep}\n'
 # Keep instruction evidence without printing the checker log.
 if x.get('B') and status=='refused':
  dis=run(['llvm-objdump-18','-dl','--no-show-raw-insn',x['B']]);lines=dis.splitlines();at=int(cutoff[1:]) if cutoff[1:].isdigit() else None;selected=[]
  for i,l in enumerate(lines):
   match=re.match(r'\s*(\d+):',l)
   if match and at is not None and int(match[1]) in range(max(0,at-8),at+9):selected.append({'B':int(match[1]),'instruction':l.strip(),'location':next((q for q in reversed(lines[max(0,i-16):i]) if q.startswith('; ')),'')})
  (R/'refusal-instructions.json').write_text(json.dumps(selected,indent=2)+'\n')
 receipt=R/'final-receipt';receipt.mkdir(exist_ok=True)
 for p in (W/'kprog/results/verify-tasks/agenerr87').iterdir():
  if p.is_file():shutil.copyfile(p,receipt/p.name)
 p=receipt/'README.md';p.write_text(p.read_text()+details)
 for n in ['records.json','jobs.json','input-evidence.json','vlog-summary.txt','refusal-instructions.json']:
  if (R/n).exists():shutil.copyfile(R/n,receipt/n)
 for job in json.loads((R/'jobs.json').read_text()):
  for p in (R/'results'/job['phase']).iterdir():
   if p.name.endswith('.json') or p.name.endswith('.log.gz'):shutil.copyfile(p,receipt/p.name)
 if status=='accepted':
  # Landing retains the committed focused tests; final verification records use the shared-tree receipt helper below.
  landing=run(['bash',C/'wt.sh','land','agenerr87']);(R/'land.log').write_text(landing)
  landed=run(['git','rev-parse','HEAD'],M).strip();state=f'landed source at {landed}'
 else:
  dropped=run(['bash',C/'wt.sh','drop','agenerr87']);(R/'drop.log').write_text(dropped);state='saved/dropped candidate; '+dropped.splitlines()[0]
 D.mkdir(parents=True,exist_ok=True)
 for p in receipt.iterdir():shutil.copyfile(p,D/p.name)
 result=f'Candidate {source} — Preserve joined arm64 equality comparisons across register moves.\n{state}\nTracee named cohort 2/3 -> {after}/3; post-xKDiTz 0/1 -> {int(status=="accepted")}/1.\nComparison checks: 198084; retained fill checks: 16384; emitter/incoming-edge checks passed.\nB {status}; processed={processed}; first refusal={cutoff}.\nNext: {nextstep}\nBlockers: '+('guest load error; claim retained, inspect load record.' if status=='load-error' else 'none.')+'\n'
 (D/'result.md').write_text(result);(C/'cx/agenerr87/result.md').write_text(result)
 (D/'handoff.md').write_text(result)
 msg=R/'final-message.txt';msg.write_text('Record joined arm64 equality comparison verdict and instruction evidence\n')
 out=run(['bash',C/'csub/commit.sh','agenerr87',msg,*sorted(str(p.relative_to(M)) for p in D.iterdir() if p.is_file())]);(R/'receipt-commit.log').write_text(out)
 commit=re.search(r'commit.sh: pushed ([0-9a-f]+)',out)
 if commit:
  result+='Receipt '+commit[1]+' — Record joined arm64 equality comparison verdict and instruction evidence.\n';(C/'cx/agenerr87/result.md').write_text(result)
 (R/'finalize.done').write_text('complete\n')
except Exception:
 (R/'finalize.error').write_text(traceback.format_exc());raise
