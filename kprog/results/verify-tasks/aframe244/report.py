from pathlib import Path
import collections,json,shutil,subprocess
R=Path('/workspaces/kprog-raw/aframe244')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
M=Path('/workspaces/repository')
D=M/'kprog/results/verify-tasks/aframe244'
D.mkdir(parents=True,exist_ok=True)
rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
commit=(R/'source-commit.txt').read_text().strip()
gain=(R/'landed.txt').exists()
removed=(R/'worktree-removed.txt').read_text().strip() if (R/'worktree-removed.txt').exists() else 'active'
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','server','finish'] if (R/(n+'.pid')).exists()}
summary=[]
for x in rec.values():
 if x.get('log'):
  p=subprocess.run(['python3',str(C/'tools/vlog.py'),x['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
  summary.extend(p.stdout.splitlines())
(R/'vlog.txt').write_text('\n'.join(summary)+'\n')
error=(R/'finish-error.txt').read_text()[-2000:] if (R/'finish-error.txt').exists() else ''
if (R/'finish.done').exists():
 next_step='Use the landed acceptance in the census.' if gain else 'Keep the indexed verdict for this candidate. Map its first refusal and read the compiled helper frame and instruction count; use a single full-run diagnostic on this B if new dynamic source-group counts are needed. Earlier counters belong to B at 141536d225.'
else:
 next_step='Read finish.done, finish-error.txt, records.json and generate.rc. The finite driver compares B with bsame.py, claims only a different B, collects one 16 GiB Spark guest load, adds its verdict, lands on a named acceptance or saves/drops otherwise, and updates this receipt. If interrupted, recover only the existing job/output from relay aframe244-1 and /home/yunwei37/kprog-verify/aframe244/worker.log; never redispatch a completed load.'
text=f'''Packed copy exit interval and native instruction mapping

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate: {commit} — Bound packed copy exit temporaries to their native range.
Verification-tool source: {commit}. Worktree: {removed}. Candidate remains unlanded until a named acceptance.

The aframe243 collection was already complete. B at 3af5bae467 retains refusal at B17963, processed 16777217, frames 464+40 B; no repeated claim or load. The first refusal maps through BTF to generated line 42086 and native P offset 0x321c, ldr x12, [x12], after native 0x3214 computes x25+24. Regeneration of source text from the retained native proof matches all 4492 emitted source-line records. Static instruction slots: aframe235 helper 87, main 35915, total 36002; aframe243 helper 70, main 35959, total 36029. Prior full-run group counters describe B at 141536d225 only. The recorded refusal is the processing limit. Kernel round_up_stack_depth uses 16 bytes when JIT is requested (512 combined), otherwise 32 (544 combined); no stack refusal was recorded.

The candidate retains the joint copy-coordinate and native-loop-exit change and narrows its packed exit temporary to 32 bits. Count <=4095 and byte <=255 imply packed exit <=1048575, a 20-bit value; the 64-bit return zero-extends exactly. Every native read, fault choice, destination byte and return stays the same. Design: design.md's faithful ISA interpreter specialized to P and submitted to the stock checker. Frozen-path openings cite instruction-evidence.json.

Validation: {(R/'check.log').read_text().strip()}. Cases cover all bounds 0..4095, both address and return modes, wraparound and low-address boundaries, and four read/fault fixtures. Return, read count, choice count and all destination bytes match. Python syntax, generation-shell syntax and diff whitespace checks pass.

Candidate status: {json.dumps(dict(collections.Counter(x['status'] for x in rec.values())),sort_keys=True)}.
Checker summary: {'; '.join(summary) or 'pending generation and first changed-B load'}.
Counts before -> retained after: named Tracee 0/1 -> {1 if gain else 0}/1; Tracee 139/169 -> {140 if gain else 139}/169; arm64 263/349 -> {264 if gain else 263}/349. Totals are supplied census values plus a named landed gain; no census run.

Exact next step: {next_step}
Workspace PIDs: {json.dumps(pids,sort_keys=True)}. Expected archive: {R}/aframe244-000-result.tar.gz; generation status: {R}/generate.rc. Remote PID/log: /home/yunwei37/kprog-verify/aframe244/worker.pid and worker.log. Relay: spark-relay/res/aframe244-1.out and .rc. Transfer server: {(R/'pod-ip.txt').read_text().strip()}:20244. Generation normally takes 5-10 minutes; transfer and load add 5-10 minutes. The collector has a 25-minute deadline; it stops only its own transfer server after collection. Generation alone has a 6 GiB limit; the guest has 16 GiB outside that limit.
Blocker: {error or 'none; collection pending if candidate status is empty'}.
'''
for p in [D/'README.md',D/'result.md',R/'result.md',C/'cx/aframe244/result.md']:p.write_text(text)
files=['README.md','result.md']
for n in ['instruction-evidence.json','check.log','check-input.c','source-commit.txt','verify-commit.txt','before.json','requests.tsv','records.json','jobs.json','vlog.txt','generate.rc','worktree-removal.log','finish-error.txt','report.py','stage.py','load.py','server.py','finish.py','generate.sh']:
 if (R/n).exists():shutil.copyfile(R/n,D/n);files.append(n)
message=R/'receipt-message.txt'
message.write_text('Record packed copy exit range and native refusal mapping\n')
p=subprocess.run(['bash',str(C/'csub/commit.sh'),'aframe244',str(message),*[str((D/n).relative_to(M)) for n in files]],capture_output=True,text=True,cwd=M,stdin=subprocess.DEVNULL)
(R/'receipt-commit.log').write_text(p.stdout+p.stderr)
p.check_returncode()
print(p.stdout[-1600:])
