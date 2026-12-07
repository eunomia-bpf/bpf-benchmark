from pathlib import Path
import json, subprocess, time, traceback
R = Path('/workspaces/kprog-raw/aframe315')
M = Path('/workspaces/repository')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W = Path('/var/tmp/kprog-worktrees/kprog-aframe315')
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
    if (R / 'generation.rc').exists() and (R / 'generation.rc').read_text().strip() != '0':
        raise RuntimeError('generation failed; see driver.log')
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
        request = C / 'spark-relay/req/aframe315-001.sh'
        temporary = request.with_suffix('.tmp')
        temporary.write_bytes((R / 'relay-load.sh').read_bytes()); temporary.rename(request)
        (R / 'dispatch.json').write_text(json.dumps(dict(server_pid=server.pid,
                    request=str(request), time=time.time()), indent=2) + '\n')
        wait_for(R / 'aframe315-000-result.tar.gz', 1200)
        run(['python3', R / 'collect.py'])
        verdict = json.loads((R / 'indexed-verdict.json').read_text()).get('verdict')
        status = 'one stock-checker verdict recorded: ' + str(verdict)
        if verdict == 'refused': run(['python3', R / 'map_refusal.py'])
    else:
        claim = json.loads((R / 'claim.json').read_text())
        status = {0: 'retained indexed verdict; unloaded', 3: 'busy claim; unloaded'}.get(claim['rc'], 'claim error')
        if claim['rc'] == 0: verdict = json.loads(claim['stdout']).get('verdict')
    if verdict == 'accepted':
        run(['bash', C / 'wt.sh', 'land', 'aframe315']); cleanup = 'landed'
    else:
        run(['bash', C / 'wt.sh', 'drop', 'aframe315']); cleanup = 'saved and dropped'
except BaseException:
    error = traceback.format_exc(); (R / 'followthrough-error.txt').write_text(error)
    status = 'follow-through error'
finally:
    if server and server.poll() is None:
        server.terminate(); server.wait(timeout=10)
    completion = dict(status=status, cleanup=cleanup, candidate=candidate,
                      started=started, finished=time.time(), error=error)
    (R / 'completion.json').write_text(json.dumps(completion, indent=2) + '\n')
    dest = M / 'kprog/results/verify-tasks/aframe315'
    dest.mkdir(parents=True, exist_ok=True)
    checks = json.loads((R/'generated-checks.json').read_text()) if (R/'generated-checks.json').exists() else None
    gain = cleanup == 'landed'
    next_step = 'Read completion.json and followthrough-error.txt; complete only the missing step, keeping indexed verdicts.'
    if gain:
        next_step = 'Add the landed post-HZ4h1r acceptance to the census; retain B without regeneration or reload.'
    elif checks and checks['rounded_chain'] > 512:
        next_step = 'Measure remaining allocation and spill slots of this candidate, then reduce the measured frame cost before any load.'
    elif verdict == 'refused':
        next_step = 'Read refusal-mapping.json and the indexed log for this candidate; change the next measured native value without changing P, flags, BTF or frame limits. Retain this verdict without a second load.'
    elif (R/'reuse.json').exists():
        next_step = 'Retain the identical B verdict without a load; inspect generated helper provenance at P+0xcb0 and the residual source-origin match before a further change.'
    text = f'aframe315: {status}. Candidate {candidate}; cleanup {cleanup}.\n\n'
    text += 'Match surviving native source operations throughout a block after scalar promotion. Direct inspection records one surviving source match behind the first instruction, explaining the absent reshape and retained 128-byte capture. The prefix, renamed-block, repeated-origin, shallow-chain and absent-origin fixture passes. Preserve native semantics, flags and helper prototypes.\n\n'
    text += 'Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ed7bcfe68b has frames 696/48 B and rounded chain 768 B; it stayed unloaded. Main allocation/spill delta against 44205744ae: +97/+124 B; helper delta +8/+20 B.\n\n'
    if checks:
        text += f"New frames {[x['bytes'] for x in checks['frames']]} B; rounded chain {checks['rounded_chain']} B; metadata agreement {checks['metadata_matches']}.\n\n"
    for n in ['comparison.txt','vlog.txt','refusal-mapping.json']:
        if (R/n).exists(): text += n+': '+(R/n).read_text().strip()+'\n\n'
    text += 'Named application counts before -> after: Tracee 140/169 -> '+('141/169' if gain else '140/169')+'; post-HZ4h1r 0/1 -> '+('1/1' if gain else '0/1')+'; arm64 275/349 -> '+('276/349' if gain else '275/349')+'. Other applications keep their receipts.\n\n'
    text += 'Exact next step: '+next_step+'\n'
    for p in [R/'result.md',C/'cx/aframe315/result.md',dest/'README.md',dest/'result.md']: p.write_text(text)
    names=['completion.json','generated-checks.json','frame-precheck.json','comparison.txt','claim.json','context.json','indexed-verdict.json','vlog.txt','refusal-mapping.json','transport.json','diagnostic-build.log','origins.cpp','reshape.log','instruction-evidence.json','source-fact-checks.json','check_source_facts.py','region-evidence.json','diagnostic-summary.json','candidate-message.txt','handoff.json','origin-test.cpp','unit-checks.json','inlined-origins.txt','repacked-origins.txt','allocation-difference.json','unit-checks.log','frame-object-comparison.json','frame-instructions.json','frame-instructions-before.json','frame-objects.json','frame-objects-before.json','analyze_frames.py','capture-fields.json','final-ir-summary.json','repack-diagnostic.log','generate.sh','package.py','collect.py','map_refusal.py','load.py','server.py','relay-load.sh','finish.py']
    for n in names:
        if (R/n).exists(): (dest/n).write_bytes((R/n).read_bytes())
    (R/'final-receipt-message.txt').write_text('Record surviving source-origin selection and generated frame verdict\n')
    paths=[str(p.relative_to(M)) for p in dest.iterdir() if p.is_file()]
    result=run([C/'csub/commit.sh','aframe315',R/'final-receipt-message.txt',*paths])
    (R/'final-receipt-commit.log').write_text(result.stdout)
    (R/'followthrough.done').write_text('complete\n')
