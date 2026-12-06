from pathlib import Path
import collections, json, subprocess, shutil, fcntl

R = Path('/workspaces/kprog-raw/aframe246')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
M = Path('/workspaces/repository')
D = M / 'kprog/results/verify-tasks/aframe246'
lock = (R / 'report.lock').open('w')
fcntl.flock(lock, fcntl.LOCK_EX)
D.mkdir(parents=True, exist_ok=True)
records = json.loads((R / 'records.json').read_text()) if (R / 'records.json').exists() else {}
source = (R / 'source-commit.txt').read_text().strip()
landed = (R / 'landed.txt').exists()
removed = (R / 'worktree-removed.txt').read_text().strip() if (R / 'worktree-removed.txt').exists() else 'active'
summary = []
for value in records.values():
    if value.get('log'):
        p = subprocess.run(['python3', str(C / 'tools/vlog.py'), value['log']],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
        summary.extend(p.stdout.splitlines())
(R / 'vlog.txt').write_text('\n'.join(summary) + '\n')
pids = {n: (R / (n + '.pid')).read_text().strip() for n in ['generate', 'server', 'finish'] if (R / (n + '.pid')).exists()}
status = dict(collections.Counter(v['status'] for v in records.values()))
error = (R / 'finish-error.txt').read_text()[-1800:] if (R / 'finish-error.txt').exists() else ''
if (R / 'finish.done').exists():
    next_step = ('Use the named acceptance at the landed commit in the census.' if landed else
                 'Keep the indexed verdict. Map this candidate\'s stopping instruction; if it reaches the processing limit, collect one diagnostic histogram for this B before choosing a further lowering change. Earlier dynamic counters describe B at 141536d225 only.')
else:
    next_step = ('Read finish.done, finish-error.txt, generate.rc and records.json. The finite driver compares with bsame.py, claims only a different B, collects one 16 GiB Spark guest load, indexes its verdict and lands a named acceptance or saves/drops otherwise. If collection is interrupted, recover only the missing archive using relay aframe246-1 and /home/yunwei37/kprog-verify/aframe246/worker.log; do not redispatch a completed load.')
text = f'''Packed copy results produced at native exits

Request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r (Tracee).
Production candidate: {source} — Produce packed native copy results only at their exits.
Verification-tool source: {source}. Worktree: {removed}. Landed: {landed}.

Previous collection is complete. B at 77caa26f57 retains its indexed refusal: processing limit at B19573, processed 16777217, frames 464+32 B. No repeated claim or load. The BTF record starting at B19560 maps B19573 to generated line 45079, the bounded scalar byte-copy expansion. Reconstructed source matches that line and maps its native loop to P 0x3604..0x3620: compare x15/x16, load byte at 0x3610, store at 0x3618, and native backedge at 0x3620. The native bound is computed at 0x3600. Static slots: helper 93, main 35959, total 36052. The recorded refusal is the processing limit; there is no recorded stack refusal.

The candidate restores the saved joint-coordinate and exact native-loop-exit representation, preserving current master changes. The new lowering produces the packed 20-bit count/byte value only at an exit and returns it immediately; the packed result has no continuing backedge lifetime. Every byte, read, independent fault choice, count and native exit stays the same. Design: design.md's faithful ISA interpreter specialized to P, compiled into B and submitted to the stock checker. Frozen-path openings cite instruction-evidence.json.

Validation: {(R / 'check.log').read_text().strip()}. All bounds 0..4095, address/count modes, six address boundaries including wraparound and four read/fault fixtures are covered. Return, read count, fault-choice count and destination bytes match. Python syntax, generation-shell syntax and diff whitespace checks pass.

Candidate status: {json.dumps(status, sort_keys=True) if status else 'generation running'}.
Checker summary: {'; '.join(summary) or 'pending generation, comparison and first changed-B load'}.
Counts before -> retained after: named Tracee 0/1 -> {1 if landed else 0}/1; Tracee 139/169 -> {140 if landed else 139}/169; arm64 263/349 -> {264 if landed else 263}/349. Totals use supplied census counts plus a named landed gain; no census run.

Exact next step: {next_step}
Workspace PIDs: {json.dumps(pids, sort_keys=True)}. Generation normally takes 5-10 minutes and transfer/load another 5-10 minutes. The finite collector deadline is 25 minutes after its start. Expected archive: {R}/aframe246-000-result.tar.gz; generation status: {R}/generate.rc; records: {R}/records.json. Spark PID/log: /home/yunwei37/kprog-verify/aframe246/worker.pid and worker.log. Relay: spark-relay/res/aframe246-1.out and .rc. Transfer: {(R / 'pod-ip.txt').read_text().strip()}:20246. Generation alone has a 6 GiB limit; the 16 GiB guest runs outside it. The collector stops only transfer server PID {pids.get('server', 'unrecorded')} after collection.
Blockers: {error or 'none; candidate collection pending' if not (R / 'finish.done').exists() else error or 'none'}.
'''
for p in [D / 'README.md', D / 'result.md', R / 'result.md', C / 'cx/aframe246/result.md']:
    p.write_text(text)
files = ['README.md', 'result.md']
for name in ['instruction-evidence.json', 'check-input.c', 'check.log', 'before.json',
             'requests.tsv', 'source-commit.txt', 'verify-commit.txt', 'records.json',
             'jobs.json', 'vlog.txt', 'generate.rc', 'worktree-removal.log',
             'finish-error.txt', 'generate.sh', 'stage.py', 'server.py', 'load.py',
             'finish.py', 'report.py']:
    if (R / name).exists():
        shutil.copyfile(R / name, D / name)
        files.append(name)
message = R / 'receipt-message.txt'
message.write_text('Record native copy exit lowering and per-program collection\n')
p = subprocess.run(['bash', str(C / 'csub/commit.sh'), 'aframe246', str(message),
                    *[str((D / n).relative_to(M)) for n in files]],
                   cwd=M, stdin=subprocess.DEVNULL, capture_output=True, text=True)
(R / 'receipt-commit.log').write_text(p.stdout + p.stderr)
p.check_returncode()
print(p.stdout[-1400:])
