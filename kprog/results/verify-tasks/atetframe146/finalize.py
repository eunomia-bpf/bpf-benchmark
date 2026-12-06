from pathlib import Path
import json,subprocess,time,traceback,re,hashlib,gzip,shutil,sys
R=Path('/workspaces/kprog-raw/atetframe146');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe146');D=M/'kprog/results/verify-tasks/atetframe146';candidate=(R/'candidate-commit.txt').read_text().strip()
def run(args):return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,capture_output=True,text=True)
try:
 while not (R/'initial-receipt.done').exists():time.sleep(1)
 deadline=time.time()+1750
 while time.time()<deadline:
  state=json.loads((R/'pipeline-state.json').read_text())
  if state['state'] in ('complete','error'):break
  time.sleep(5)
 else:raise RuntimeError('background pipeline deadline: preserve jobs and candidate; read current pipeline-state.json')
 records=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 accepted=any(x['status']=='accepted' for x in records)
 for n in ['lookup.json','claim.json']:
  if (R/n).exists():
   value=json.loads((R/n).read_text());accepted|=value.get('verdict')=='accepted'
 evidence=None
 if records:
  record=records[0];b=Path(record['B']);s=(R/'vlog.txt').read_text();match=re.search(r'\tB(\d+)\t',s)
  evidence=dict(request=record['key'],source_commit=record['source_commit'],verify_commit=record['verify_commit'],verdict=record['status'],B_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),log=record['log'],vlog=s.strip(),frame=json.loads((R/'layout.json').read_text()))
  if match:
   instruction=int(match[1]);evidence['instruction']=instruction
   sys.path.insert(0,str(R));from map_btf import source_line
   line=source_line(b,instruction);evidence['BTF_source_at_or_before']=line
   if line and line['file'].endswith('trusted_arm64.bpf.c'):
    anchors=json.loads((R/'generated-line-map.json').read_text())['anchors'];prior=[int(n) for n in anchors if int(n)<=line['line']]
    if prior:evidence['native_pc_at_source_line']='0x'+anchors[str(max(prior))]
   asm=run(['llvm-objdump-18','-d',b]);assert asm.returncode==0
   evidence['B_instructions']=[l.strip() for l in asm.stdout.splitlines() if (m:=re.match(r'\s*(\d+):',l)) and abs(int(m[1])-instruction)<=8]
   if 'native_pc_at_source_line' in evidence:
    pc=int(evidence['native_pc_at_source_line'],16);native=run(['aarch64-linux-gnu-objdump','-dr',b.with_name('trusted_arm64.proof.o')]);assert native.returncode==0
    evidence['P_instructions']=[l.strip() for l in native.stdout.splitlines() if (m:=re.match(r'\s*([0-9a-f]+):',l)) and abs(int(m[1],16)-pc)<=32]
  (R/'candidate-instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 action='land' if accepted else 'drop';finish=run(['bash',C/'wt.sh',action,'atetframe146']);(R/'worktree-finish.log').write_text(finish.stdout+finish.stderr)
 final=dict(action=action,exit_code=finish.returncode,pipeline=state,accepted=accepted,source_candidate=candidate,finished_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
 if accepted and finish.returncode==0:
  m=re.search(r'landed ([0-9a-f]+)',finish.stdout)
  final['landed_commit']=m[1] if m else None
 (R/'worktree-finish.json').write_text(json.dumps(final,indent=2)+'\n')
 files=[]
 for name in ['worktree-finish.json','layout.json','comparison.txt','load-results.json','vlog.txt','lookup.json','claim.json','claim.rc','atetframe146-001-identity.json','pipeline-state.json','candidate-instruction-evidence.json','generated-line-map.json']:
  p=R/name
  if p.exists():(D/name).write_bytes(p.read_bytes());files.append(str((D/name).relative_to(M)))
 after='1/1' if accepted and finish.returncode==0 else '0/1'
 nextstep=('Generate the other fourteen still-refused requests from landed source, compare retained B and load each changed reserved B once.' if after=='1/1' else 'Read candidate-instruction-evidence.json and continue the newly measured instruction from saved '+candidate+'; do not repeat its indexed load. Recover only the unfinished step if pipeline-state.json records an error.')
 detail=(R/'vlog.txt').read_text().strip() if (R/'vlog.txt').exists() else json.dumps(state)
 finaltext=f'\nCompletion: {detail}. Worktree {action} exit {finish.returncode}; source {candidate}. Named Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Exact next step: {nextstep}\n'
 for p in [D/'README.md',D/'result.md',R/'result.md',C/'cx/atetframe146/result.md']:
  with p.open('a') as f:f.write(finaltext)
 files += ['kprog/results/verify-tasks/atetframe146/README.md','kprog/results/verify-tasks/atetframe146/result.md']
 (R/'final-receipt-message.txt').write_text('Record bounded byte-comparison candidate completion\n')
 result=run([C/'csub/commit.sh','atetframe146-final',R/'final-receipt-message.txt',*files]);(R/'final-receipt-commit.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
 (R/'finalizer.done').write_text('complete\n')
except BaseException:
 (R/'finalizer-error.log').write_text(traceback.format_exc());raise
