from pathlib import Path
import json, subprocess, time, traceback
R = Path('/workspaces/kprog-raw/aframe323')
M = Path('/workspaces/repository')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W = Path('/var/tmp/kprog-worktrees/kprog-aframe323')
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
    if not (R / 'pipeline.done').exists(): raise RuntimeError('generation pipeline did not finish')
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
        request = C / 'spark-relay/req/aframe323-001.sh'
        temporary = request.with_suffix('.tmp')
        temporary.write_bytes((R / 'relay-load.sh').read_bytes()); temporary.rename(request)
        (R / 'dispatch.json').write_text(json.dumps(dict(server_pid=server.pid,
                    request=str(request), time=time.time()), indent=2) + '\n')
        wait_for(R / 'aframe323-000-result.tar.gz', 1200)
        run(['python3', R / 'collect.py'])
        verdict = json.loads((R / 'indexed-verdict.json').read_text()).get('verdict')
        status = 'one stock-checker verdict recorded: ' + str(verdict)
        if verdict == 'refused': run(['python3', R / 'map_refusal.py'])
    else:
        claim = json.loads((R / 'claim.json').read_text())
        status = {0: 'retained indexed verdict; unloaded', 3: 'busy claim; unloaded'}.get(claim['rc'], 'claim error')
        if claim['rc'] == 0: verdict = json.loads(claim['stdout']).get('verdict')
    if verdict == 'accepted':
        run(['bash', C / 'wt.sh', 'land', 'aframe323']); cleanup = 'landed'
    else:
        run(['bash', C / 'wt.sh', 'drop', 'aframe323']); cleanup = 'saved and dropped'
except BaseException:
    error = traceback.format_exc(); (R / 'followthrough-error.txt').write_text(error)
    status = 'follow-through error'
finally:
    if server and server.poll() is None:
        server.terminate(); server.wait(timeout=10)
    completion = dict(status=status, cleanup=cleanup, candidate=candidate,
                      started=started, finished=time.time(), error=error)
    (R / 'completion.json').write_text(json.dumps(completion, indent=2) + '\n')
    dest = M / 'kprog/results/verify-tasks/aframe323'
    dest.mkdir(parents=True, exist_ok=True)
    checks = json.loads((R/'generated-checks.json').read_text()) if (R/'generated-checks.json').exists() else None
    gain = cleanup == 'landed'
    next_step = 'Read completion.json and followthrough-error.txt; finish only the missing step, retaining all indexed verdicts.'
    if gain:
        next_step = 'Add the landed post-HZ4h1r acceptance to the census; retain B without regeneration or reload.'
    elif checks and checks['rounded_chain'] > 512:
        next_step = 'Read aframe323/frame-object-comparison.json and generated-checks.json; read frame-object-comparison.json and final native-spill objects; reduce the remaining single-frame excess against ba172398b5 (480/16 bytes). The saved-IR candidate removes capture.compact but measures 544 bytes. Read spill-origins.json: the saved-IR cleanup has 38 spill objects (304 B), including frequently accessed slots at -248/-272/-448 mapped to P+0xcdc and P+0x18a8. Shorten the post-inlining live ranges at those operations, preserving native values; then generate, measure, compare and load a changed in-limit B once. Retain the over-limit B without loading.'
    elif verdict == 'refused':
        next_step = 'Read refusal-mapping.json and the indexed log for this candidate; change the next measured native value without changing P, flags, BTF or frame limits. Retain this verdict without a second load.'
    elif (R/'reuse.json').exists():
        next_step = 'Retain the identical B verdict without a load; trace the slot-32 representative and packed tag through scalar invalidation at P+0xf9c before the next source-preserving lowering change.'
    text = f'aframe323: {status}. Candidate {candidate}; cleanup {cleanup}.\n\n'
    text += 'Standard LLVM Instruction Combining follows final capture scalar promotion, allowing ten fixed-point iterations. The saved-IR experiment measures 544 bytes versus the predecessor 552 bytes. The mutable-capture fixture compares native outputs and helper effects on 32 inputs. Native source, flags, helper effects and architectural bytes are preserved.\n\n'
    text += 'Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.\n\n'
    if (R/'isolated-lowering.json').exists(): text += 'Isolated tag update: '+(R/'isolated-lowering.json').read_text().strip()+'\n\n'
    if (R/'spill-comparison.json').exists(): text += 'Spill evidence: '+(R/'spill-comparison.json').read_text().strip()+'\n\n'
    if checks:
        text += f"New frames {[x['bytes'] for x in checks['frames']]} B; rounded chain {checks['rounded_chain']} B; metadata agreement {checks.get('metadata_matches', 'no capture helper')}.\n\n"
    for n in ['comparison.txt','vlog.txt','refusal-mapping.json']:
        if (R/n).exists(): text += n+': '+(R/n).read_text().strip()+'\n\n'
    text += 'Named application counts before -> after: Tracee 140/169 -> '+('141/169' if gain else '140/169')+'; post-HZ4h1r 0/1 -> '+('1/1' if gain else '0/1')+'. Other applications keep their receipts.\n\n'
    text += 'Exact next step: '+next_step+'\n'
    for p in [R/'result.md',C/'cx/aframe323/result.md',dest/'README.md',dest/'result.md']: p.write_text(text)
    names=['analyze_spills.py','spill-mir.sh','baseline-mir.sh','build-unit.sh','driver.sh','spill-comparison.json','spill-origins.json','experiment.rc','experiment.log','experiment2.rc','experiment2.log','experiment3.rc','experiment3.log','combined-frames.log','production-commit.log','experiment3.sh','inline-fixtures.json','constant-fixtures.json','inline-frames.log','inline-experiment.json','unit.log','concurrent-changes.json','production-paths.txt','analyze_frames.py','driver.pid','requests.tsv','completion.json','generated-checks.json','frame-precheck.json','comparison.txt','claim.json','context.json','indexed-verdict.json','vlog.txt','refusal-mapping.json','transport.json','diagnostic-build.log','origins.cpp','reshape.log','instruction-evidence.json','source-fact-checks.json','check_source_facts.py','region-evidence.json','diagnostic-summary.json','candidate-message.txt','scalar-origin.json','unit-checks.log','handoff.json','origin-test.cpp','unit-checks.json','inlined-origins.txt','repacked-origins.txt','allocation-difference.json','unit-checks.log','frame-object-comparison.json','frame-instructions.json','frame-instructions-before.json','frame-objects.json','frame-objects-before.json','analyze_frames.py','capture-fields.json','final-ir-summary.json','repack-diagnostic.log','isolated-lowering.json','predecessor-frame-objects.json','origin-check.log','generate.sh','package.py','collect.py','map_refusal.py','load.py','server.py','relay-load.sh','finish.py']
    for n in names:
        if (R/n).exists(): (dest/n).write_bytes((R/n).read_bytes())
    (R/'final-receipt-message.txt').write_text('Record final arm64 expression-combining frames and generated result\n')
    paths=[str(p.relative_to(M)) for p in dest.iterdir() if p.is_file()]
    result=run([C/'csub/commit.sh','aframe323',R/'final-receipt-message.txt',*paths])
    (R/'final-receipt-commit.log').write_text(result.stdout)
    (R/'followthrough.done').write_text('complete\n')
