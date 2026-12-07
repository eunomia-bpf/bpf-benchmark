from pathlib import Path
import json, subprocess, time, traceback
R = Path('/workspaces/kprog-raw/aframe308')
M = Path('/workspaces/repository')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W = Path('/var/tmp/kprog-worktrees/kprog-aframe308')
started = time.time(); server = None; status = 'generation pending'
cleanup = None; error = None; verdict = None
candidate = subprocess.check_output(['git', '-C', str(W), 'rev-parse', 'HEAD'],
                                    stdin=subprocess.DEVNULL, text=True).strip()
def run(args):
    p = subprocess.run(list(map(str, args)), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    with (R / 'followthrough.log').open('a') as f: f.write(p.stdout)
    if p.returncode: raise RuntimeError(str(args[0]) + ' exit ' + str(p.returncode))
    return p
def wait_for(path, seconds):
    deadline = time.time() + seconds
    while not path.exists():
        if time.time() > deadline: raise TimeoutError(str(path))
        time.sleep(5)
try:
    wait_for(R / 'pipeline.done', 1800)
    if (R / 'generation.rc').read_text().strip() != '0':
        raise RuntimeError('generation failed; see generation.log')
    if (R / 'new-frames.rc').read_text().strip() != '0':
        raise RuntimeError('frame measurement failed; see new-frames.log')
    run(['python3', R / 'check_generated.py'])
    run(['python3', R / 'analyze_frames.py'])
    run(['python3', R / 'package.py'])
    if (R / 'frame-precheck.json').exists(): status = 'above frame limit; unloaded'
    elif (R / 'reuse.json').exists(): status = 'same B; no load'
    elif (R / 'jobs.json').exists():
        server = subprocess.Popen(['python3', str(R / 'server.py')],
                    stdin=subprocess.DEVNULL, stdout=(R / 'server.log').open('ab'),
                    stderr=subprocess.STDOUT, start_new_session=True)
        (R / 'server.pid').write_text(str(server.pid) + '\n')
        request = C / 'spark-relay/req/aframe308-001.sh'
        temporary = request.with_suffix('.tmp')
        temporary.write_bytes((R / 'relay-load.sh').read_bytes()); temporary.rename(request)
        (R / 'dispatch.json').write_text(json.dumps(dict(server_pid=server.pid,
                    request=str(request), time=time.time()), indent=2) + '\n')
        wait_for(R / 'aframe308-000-result.tar.gz', 1200)
        run(['python3', R / 'collect.py'])
        verdict = json.loads((R / 'indexed-verdict.json').read_text()).get('verdict')
        status = 'one stock-checker verdict recorded: ' + str(verdict)
        if verdict == 'refused': run(['python3', R / 'map_refusal.py'])
    else:
        claim = json.loads((R / 'claim.json').read_text())
        status = {0: 'retained indexed verdict; unloaded', 3: 'busy claim; unloaded'}.get(claim['rc'], 'claim error')
        if claim['rc'] == 0: verdict = json.loads(claim['stdout']).get('verdict')
    if verdict == 'accepted':
        run(['bash', C / 'wt.sh', 'land', 'aframe308']); cleanup = 'landed'
    else:
        run(['bash', C / 'wt.sh', 'drop', 'aframe308']); cleanup = 'saved and dropped'
except BaseException:
    error = traceback.format_exc(); (R / 'followthrough-error.txt').write_text(error)
    status = 'follow-through error'
finally:
    if server and server.poll() is None: server.terminate(); server.wait(timeout=10)
    completion = dict(status=status, cleanup=cleanup, candidate=candidate,
                      started=started, finished=time.time(), error=error)
    (R / 'completion.json').write_text(json.dumps(completion, indent=2) + '\n')
    dest = M / 'kprog/results/verify-tasks/aframe308'; dest.mkdir(parents=True, exist_ok=True)
    checks = json.loads((R / 'generated-checks.json').read_text()) if (R / 'generated-checks.json').exists() else None
    text = 'aframe308: ' + status + '.\n\n'
    text += 'Candidate ' + candidate + ' integrates the retained 2f3cfc4d07 lowering and selects cond.false2900659.i.i, the residual boundary corresponding to cond.false2900144.i.i at 7049ffee62. The three-level source origin is [108511, 70516, 32498]; all 87 normalized instruction shapes agree. Debug/source-location identifiers and SSA names are normalized for this comparison.\n\n'
    text += 'Per-slot comparison against 7049ffee62: entry allocation/spill/padding 326/152/2 B -> 367/288/9 B, entry frame 480 -> 664 B; helper allocation/spill/padding 0/16/0 B -> 8/44/4 B, helper frame 16 -> 56 B. The later B has a 128-byte capture at -344 and a 736-byte rounded chain. frame-slots-vs-7049.json records every allocation and spill slot. B at 7049ffee62 remains refused at B144708 / P+0x5d40 after 5120 processed instructions. B at 2f3cfc4d07 remains unloaded.\n\n'
    if checks:
        text += 'Fresh frames: ' + str([f['bytes'] for f in checks['frames']]) + ' B; rounded chain ' + str(checks['rounded_chain']) + ' B. LLVM/BTF metadata agreement: ' + str(checks['metadata_matches']) + '.\n\n'
    for name in ['comparison.txt', 'vlog.txt']:
        if (R / name).exists(): text += name + ': ' + (R / name).read_text().strip() + '\n\n'
    if (R / 'refusal-mapping.json').exists():
        text += 'First refusal mapping: ' + json.dumps(json.loads((R / 'refusal-mapping.json').read_text())) + '\n\n'
    gain = cleanup == 'landed'
    text += 'Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> ' + ('141/169' if gain else '140/169') + '; arm64 264/349 -> ' + ('265/349' if gain else '264/349') + '; post-HZ4h1r 0/1 -> ' + ('1/1' if gain else '0/1') + '.\n\n'
    if error:
        next_step = 'Read followthrough-error.txt and complete its missing step; keep completed generation and indexed verdicts. Inspect claim.json before any load. Save/drop any remaining worktree before its three-hour TTL.'
    elif gain:
        next_step = 'Record the landed acceptance in the census; the named request needs no regeneration or reload.'
    elif checks and checks['rounded_chain'] > 512:
        next_step = 'Target the remaining measured slots in frame-object-comparison.json; keep the selected residual boundary and complete-word coordinate stores. Generate only post-HZ4h1r, compare, and load a changed within-limit B once under its claim.'
    elif verdict == 'refused':
        next_step = 'Use refusal-mapping.json and the indexed log to change the next value at the first refusing instruction while preserving native semantics and BTF. Keep this verdict beside B144708 / P+0x5d40 / 5120.'
    else:
        next_step = 'Read claim.json and completion.json; continue only the missing step without repeating an indexed load.'
    text += 'Cleanup: ' + str(cleanup) + '. Exact next step: ' + next_step + '\n'
    for p in [R / 'result.md', C / 'cx/aframe308/result.md', dest / 'README.md', dest / 'result.md']: p.write_text(text)
    names = ['completion.json', 'residual-origin.json', 'frame-slots-vs-7049.json',
             'generated-checks.json', 'frame-precheck.json', 'comparison.txt',
             'frame-instructions.json', 'frame-object-comparison.json', 'claim.json',
             'context.json', 'indexed-verdict.json', 'vlog.txt', 'refusal-mapping.json', 'transport.json']
    for name in names:
        if (R / name).exists(): (dest / name).write_bytes((R / name).read_bytes())
    (R / 'final-receipt-message.txt').write_text('Record arm64 residual selection frames and first verdict\n')
    paths = [str(p.relative_to(M)) for p in dest.iterdir() if p.is_file()]
    result = run([C / 'csub/commit.sh', 'aframe308', R / 'final-receipt-message.txt', *paths])
    (R / 'final-receipt-commit.log').write_text(result.stdout)
    (R / 'followthrough.done').write_text('complete\n')
