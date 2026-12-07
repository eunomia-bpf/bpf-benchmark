from pathlib import Path
import hashlib, importlib.util, json, os, shutil, subprocess, time, traceback

R = Path('/workspaces/kprog-raw/atetframe257')
W = Path('/var/tmp/kprog-worktrees/kprog-atetframe257')
T = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
CO = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
KEY = 'arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
B = R / 'gen' / KEY / 'trusted_arm64.bpf.o'
OLD = Path('/workspaces/kprog-raw/atetframe250/gen') / KEY / 'trusted_arm64.bpf.o'
phase = 'atetframe257-001'
server = None
deadline = time.time() + 1500

def run(args):
    return subprocess.run(list(map(str, args)), stdin=subprocess.DEVNULL,
                          capture_output=True, text=True)

def state(stage, **data):
    (R / 'pipeline-state.json').write_text(json.dumps(dict(stage=stage, **data), indent=2) + '\n')

try:
    state('generation', candidate=(R/'candidate-commit.txt').read_text().strip())
    while not (R/'generate.rc').exists():
        if time.time() > deadline:
            raise TimeoutError('generation pending; retained outputs and candidate commit')
        time.sleep(5)
    assert (R/'generate.rc').read_text().strip() == '0', 'generation error'
    generated = json.loads((B.parent/'gen.json').read_text())
    assert generated['status'] == 'generated' and not generated['source_diff']
    assert generated['source_commit'] == (R/'candidate-commit.txt').read_text().strip()
    comparison = run(['python3', T/'bsame.py', OLD, B])
    assert comparison.returncode == 0, comparison.stderr
    (R/'comparison.txt').write_text(comparison.stdout)
    spec = importlib.util.spec_from_file_location('verdict_context', T/'vindex.py')
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    row = (R/'requests.tsv').read_text().splitlines()[0].split('\t')
    inner = json.loads((Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(KEY+'.json')).read_text())
    digest = hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
    ctx = R/'JJoagQ.context.json'
    ctx.write_text(json.dumps(v.request_context(row, json.loads((B.parent/'artifacts.json').read_text()), digest, inner), indent=2)+'\n')
    if comparison.stdout.startswith('same'):
        lookup = run(['python3', T/'vindex.py', 'lookup', B, ctx])
        (R/'lookup.json').write_text(lookup.stdout)
        assert lookup.returncode == 0, lookup.stderr
        state('retained', detail='same B; zero loads', lookup=json.loads(lookup.stdout))
    else:
        claim = run(['python3', T/'vindex.py', 'claim', B, ctx, 'atetframe257'])
        (R/'claim.rc').write_text(str(claim.returncode)+'\n')
        (R/'claim.json').write_text(claim.stdout)
        (R/'claim.stderr').write_text(claim.stderr)
        if claim.returncode in (0, 3):
            state('retained' if claim.returncode == 0 else 'busy', claim=json.loads(claim.stdout))
        else:
            assert claim.returncode == 1, claim.stderr
            prep = run(['python3', R/'prepare.py'])
            assert prep.returncode == 0, prep.stderr
            output = (R/'server.log').open('ab')
            server = subprocess.Popen(['python3', str(R/'load-server.py')], stdin=subprocess.DEVNULL,
                                      stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
            (R/'server.pid').write_text(str(server.pid)+'\n')
            time.sleep(1)
            assert server.poll() is None, 'transfer server exited'
            req = CO/'spark-relay/req/atetframe257-001.sh'
            assert not req.exists() and not (CO/'spark-relay/done'/req.name).exists()
            shutil.copyfile(R/'relay-launch.sh', req)
            state('load submitted', server_pid=server.pid, request=str(req))
            archive = R/(phase+'-result.tar.gz')
            while not archive.exists():
                if time.time() > deadline:
                    state('load pending', server_pid=server.pid, expected=str(archive))
                    raise TimeoutError('Spark result pending; keep transfer server running')
                time.sleep(5)
            collected = run(['python3', R/'collect.py'])
            (R/'collect.log').write_text(collected.stdout+collected.stderr)
            assert collected.returncode == 0, collected.stderr
            records = json.loads((R/'load-results.json').read_text())
            state('verdict indexed', verdicts=[r['status'] for r in records])
            server.terminate()
            server.wait(timeout=10)
    outcome = json.loads((R/'pipeline-state.json').read_text())
    verdict = None
    if outcome['stage'] == 'verdict indexed':
        verdict = outcome['verdicts'][0]
    elif outcome['stage'] == 'retained':
        retained = outcome.get('lookup', outcome.get('claim', {}))
        verdict = retained.get('verdict')
    action = 'land' if verdict == 'accepted' else 'drop'
    cleanup = run(['bash', CO/'wt.sh', action, 'atetframe257'])
    (R/('worktree-'+action+'.log')).write_text(cleanup.stdout+cleanup.stderr)
    assert cleanup.returncode == 0, cleanup.stderr
    state('complete', verdict=verdict, action=action, outcome=outcome, detail=cleanup.stdout.strip())
    (R/'pipeline.done').write_text('complete\n')
except Exception:
    (R/'pipeline.error').write_text(traceback.format_exc())
    print(traceback.format_exc(), flush=True)
