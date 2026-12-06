from pathlib import Path
import subprocess,json,shutil,collections
R=Path('/workspaces/kprog-raw/aframe243');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');M=Path('/workspaces/repository');D=M/'kprog/results/verify-tasks/aframe243';D.mkdir(parents=True,exist_ok=True)
rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};coverage=json.loads((R/'coverage.json').read_text());commit=(R/'source-commit.txt').read_text().strip();statuses=dict(collections.Counter(x['status'] for x in rec.values()));gain=(R/'landed.txt').exists();removed=(R/'worktree-removed.txt').read_text().strip() if (R/'worktree-removed.txt').exists() else 'active'
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','server','finish'] if (R/(n+'.pid')).exists()}
checks='\n'.join((R/'check.log').read_text().splitlines());summaries=[]
for x in rec.values():
 if x.get('log'):
  p=subprocess.run(['python3',str(C/'tools/vlog.py'),x['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL);summaries.extend(p.stdout.splitlines());
(R/'vlog.txt').write_text('\n'.join(summaries)+'\n')
error=(R/'finish-error.txt').read_text()[-2000:] if (R/'finish-error.txt').exists() else ''
next_step=('Use the landed named verdict in the next census.' if gain else 'Keep the candidate B and its indexed verdict. Map its first refusal through its BTF/native proof, compare the sole helper instruction count with the measured baseline, and choose the next compiler change from that instruction evidence.') if (R/'finish.done').exists() else 'Read finish.done, finish-error.txt, records.json and generate.rc. The finite driver collects the single changed B, adds its indexed verdict, lands only a named acceptance or saves/drops the candidate otherwise, then commits this receipt. If collection stops, read relay aframe243-1 and /home/yunwei37/kprog-verify/aframe243/worker.log; recover only the existing job/output, without dispatching another load.'
text=f'''Counted-copy coordinate and iterator candidate

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate: {commit} — Combine counted-copy coordinates and native loop exits.
Saved aframe235 chain restored together on master base 2b75be013c; candidate remains unlanded until a named acceptance. Worktree state: {removed}. Verification-tool source: {commit}; kernel, checker binary, native P and map context remain the retained inputs.

Read the aframe242 full-run counters once and independently checked their totals and index range: {json.dumps(coverage,sort_keys=True)}. Every one of 36002 instruction slots is represented by a count or explicit zero; 25350 were visited. The sequence covers 0..16777216 with zero gaps. The sole copy helper accounts for 4148745 visits. Leading source groups: iterator 1037444, destination write 786075, result packing 661661, helper entry 462558, cleanup return 241923, address/fault choice 197470, byte initialization 189608. instruction-evidence.json preserves the mapped sites and source groups. The predecessor B at 141536d225 keeps its indexed refusal at B28937, processed 16777217, frames 464+32 B.

One joint candidate combines the native bound and two boolean modes into one scalar argument, uses exactly the native iterator extent, and carries one packed exit result through common cleanup. This removes separate mode arguments and the per-iteration bound comparison while preserving every read, write, independent fault choice and native return. All three callers encode the same length/address/count contract. No native check or refusal is added. This follows design.md's faithful specialized interpreter sentence. Frozen-path openings cite the full-run instruction evidence.

Validation: {checks}. Python and generation-shell syntax passed. Differential cases cover all bounds 0..4095, both scalar/address modes, both return modes, six bases including wraparound and low-address boundaries, and four read/fault fixtures; return values, read counts, fault-choice counts and every destination byte match. The stock checker's single new-B load establishes compiled frames and its own verdict.

Current candidate statuses: {json.dumps(statuses,sort_keys=True)}.
Comparison and reservation: {json.dumps({k:dict(comparison=v.get('comparison'),claim_rc=v.get('claim_rc'),mode=v.get('mode'),status=v.get('status')) for k,v in rec.items()},sort_keys=True)}.
Checker summary: {'; '.join(summaries) or 'pending generation and first changed-B load'}.
Counts before -> retained after: named Tracee 0/1 -> {1 if gain else 0}/1; Tracee 139/169 -> {140 if gain else 139}/169; arm64 263/349 -> {264 if gain else 263}/349. Application totals are supplied census values plus a named landed gain; no census was run.

Exact next step: {next_step}
Workspace PIDs: {json.dumps(pids,sort_keys=True)}. Raw output: {R}/. Expected archive: {R}/aframe243-000-result.tar.gz. Relay: spark-relay/res/aframe243-1.out and .rc. Remote PID/log: /home/yunwei37/kprog-verify/aframe243/worker.pid and worker.log. Transfer server: {(R/'pod-ip.txt').read_text().strip()}:20243. Generation normally takes 5-10 minutes; relay and load add 5-10 minutes. The finite driver has a 25-minute deadline and stops only this task's server after collection. Generation alone has the 6 GiB address-space limit; the guest has 16 GiB outside that limit.
Blocker: {error or 'none; asynchronous generation/load collection if still pending'}.
'''
for p in [D/'README.md',D/'result.md',R/'result.md',C/'cx/aframe243/result.md']:p.write_text(text)
files=['README.md','result.md']
for n in ['coverage.json','check.log','check-input.c','source-commit.txt','verify-commit.txt','before.json','requests.tsv','records.json','jobs.json','vlog.txt','generate.rc','worktree-removal.log','finish-error.txt','report.py','stage.py','load.py','server.py','finish.py','generate.sh']:
 if (R/n).exists():shutil.copyfile(R/n,D/n);files.append(n)
shutil.copyfile(M/'kprog/results/verify-tasks/aframe242/instruction-evidence.json',D/'instruction-evidence.json');files.append('instruction-evidence.json')
message=R/'receipt-message.txt';message.write_text('Record counted-copy coordinates and full-run instruction evidence\n')
p=subprocess.run(['bash',str(C/'csub/commit.sh'),'aframe243',str(message),*[str((D/n).relative_to(M)) for n in files]],capture_output=True,text=True,cwd=M,stdin=subprocess.DEVNULL)
(R/'receipt-commit.log').write_text(p.stdout+p.stderr);p.check_returncode();print(p.stdout[-1600:])
