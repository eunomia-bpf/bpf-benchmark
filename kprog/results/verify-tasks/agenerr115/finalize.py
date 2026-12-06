from pathlib import Path
import hashlib,json,os,shutil,signal,subprocess
R=Path('/workspaces/kprog-raw/agenerr115');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-agenerr115')
x=next(iter(json.loads((R/'records.json').read_text()).values()))
assert x['status'] in ('accepted','refused','generation-error','load-error','claim-busy'),x['status']
gain=x['status']=='accepted';action='land' if gain else 'drop'
with (R/('worktree-'+action+'.log')).open('w') as f:
 p=subprocess.run(['bash',str(C/'wt.sh'),action,'agenerr115'],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
assert p.returncode==0,action
if not (R/'server-stopped.txt').exists():
 pid=int((R/'server.pid').read_text());q=Path('/proc')/str(pid)/'cmdline'
 if q.exists() and str(R/'loadserver.py').encode() in q.read_bytes():os.kill(pid,signal.SIGTERM)
 (R/'server-stopped.txt').write_text('Transfer server stopped.\n')
if x.get('log') and Path(x['log']).exists():
 with (R/'vlog-summary.txt').open('w') as f:subprocess.run(['python3',str(C/'tools/vlog.py'),x['log']],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
next_step=('Retain the landed acceptance and include it in the coordinator census.' if gain else 'Read the new indexed verdict and map its first refusal through its own BTF. If it reaches the processing limit, take that new B\'s one permitted state capture. Restore the saved agenerr115 candidate chain in a fresh task worktree before the next measured lowering change. Do not repeat the 8f44b00e5c load or diagnostic.')
text=f'''agenerr115: arm64 Tracee grouped dead-tag updates

Tracee named 2/3 -> {3 if gain else 2}/3; post-xKDiTz 0/1 -> {1 if gain else 0}/1.
Production candidate 9b12dc6811a4cb67997ea34157272e0c9279b338; source {x.get('source_commit')}; verification source {x.get('verify_commit')}; status {x['status']}; comparison {x.get('comparison')}; mode {x.get('mode')}. Worktree {action} completed.

The retained 8f44b00e5c B remains refused at B22499 after 16777217 processed instructions, frame 368 B. B22499 is the slot-8 normalization before native P0x2f5c (TBZ w9, bit 17), generated line 40894, label line 40885. The preceding source comment belongs to P0x2f58; the containing label identifies P0x2f5c. All 5711 embedded source lines match the reconstructed source.
Its one permitted diagnostic captured 1631393 instruction visits and 4789 distinct instructions in a 1073741823-byte rotating log. B22690 and B22692..B22702 each have 4465 visits and map to native P0x2f6c, STP xzr,xzr,[sp,#88]. The indexed verdict is unchanged. Full-state classes, when present, are recorded separately in entry-classes.json.

The measured change combines the 32 dead logical-tag updates before P0x2f5c into eight packed-word updates. Each mask leaves live sibling nibbles and native bytes intact. Live slots 3,4,5,26 remain preserved. Independent-array checks pass 8192 reset executions over 512 capacities and 1024 reset masks. Generation runs within 6 GiB; the 16 GiB Spark guest runs outside that limit. bsame and vindex stop retained or busy matches before loading; each changed B receives one load.

Raw evidence: /workspaces/kprog-raw/agenerr115/.
Next: {next_step}
Blockers: {'none' if x['status'] in ('accepted','refused') else x['status']}. Background jobs: none after completion.
'''
identity=dict(source_commit=x.get('source_commit'),verify_commit=x.get('verify_commit'),status=x['status'],mode=x.get('mode'),object=x.get('B'),log=x.get('log'),landed=gain,action=action)
if x.get('B'):identity['object_sha256']=hashlib.sha256(Path(x['B']).read_bytes()).hexdigest()
(R/'artifact-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
for n in ['README.md','result.md']:(R/n).write_text(text)
dst=M/'kprog/results/verify-tasks/agenerr115';dst.mkdir(exist_ok=True)
names=['README.md','result.md','records.json','artifact-identity.json','restored-commits.json','first-refusal-map.json','source-map-check.json','source-map.json','check_reset_masks.py','mask-check.log','finalize.py','analyze_entries.py']
for n in ['entry-classes.json','vlog-summary.txt']:
 if (R/n).exists():names.append(n)
for n in names:shutil.copy2(R/n,dst/n)
for n in ['identity.json','histogram.json']:shutil.copy2(R/'diagnostic'/n,dst/('diagnostic-'+n))
(C/'cx/agenerr115/result.md').write_text(text)
(R/'receipt-message.txt').write_text('Record arm64 Tracee grouped tag-reset verdict and instruction evidence\n')
with (R/'receipt-commit.log').open('w') as f:subprocess.run([str(C/'csub/commit.sh'),'agenerr115',str(R/'receipt-message.txt'),*[str(p.relative_to(M)) for p in sorted(dst.iterdir()) if p.is_file()]],cwd=M,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/results/verify-tasks/agenerr115'],cwd=M,text=True).strip()
(R/'receipt-commit.txt').write_text(commit+'\n');(C/'cx/agenerr115/result.md').write_text(text+'\nReceipt commit '+commit+'\n');(R/'finalize.done').write_text('complete\n');print('finalized',x['status'],action,commit,flush=True)
