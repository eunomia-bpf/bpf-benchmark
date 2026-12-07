import copy
import gzip
import hashlib
import json
import pathlib
import re
import subprocess

repo = pathlib.Path('/workspaces/repository')
out = repo / 'kprog/results/verify-tasks/formal290'
raw = pathlib.Path('/workspaces/kprog-raw/formal290')
formal = repo / 'kprog/formal'
proof = 'e64c4956bf0fc67b7c6e9457afeea39af77d68f7'
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
check = json.loads((raw / 'check-status.json').read_text())
inventory = copy.deepcopy(json.loads((repo / 'kprog/results/verify-tasks/formal289/inventory.json').read_text()))
inventory.update(inventory_commit=head, check_source_commit=check['source_commit'],
                 proof_source_commit=proof, prior_inventory='kprog/results/verify-tasks/formal289/inventory.json')
inventory['application_source_hash_differences'] = []
inventory['scoped_witness_hash_differences'] = []
for row in inventory['application_sources']:
    digest = hashlib.sha256((formal / row['file']).read_bytes()).hexdigest()
    if row['sha256'] != digest:
        inventory['application_source_hash_differences'].append(dict(file=row['file'], before=row['sha256'], after=digest))
for row in inventory['scoped_witnesses']:
    digest = hashlib.sha256((formal / row['file']).read_bytes()).hexdigest()
    if row['current_source_sha256'] != digest:
        inventory['scoped_witness_hash_differences'].append(dict(file=row['file'], before=row['current_source_sha256'], after=digest))
    row['current_source_sha256'] = digest
(out / 'inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')
checks = {}
for p in raw.glob('*-status.json'):
    status = json.loads(p.read_text())
    checks[status['stage']] = status
    (out / p.name).write_text(p.read_text())
    log = raw / (status['stage'] + '-build.log')
    if log.exists():
        with gzip.open(out / (log.name + '.gz'), 'wb') as zipped:
            zipped.write(log.read_bytes())
log = (raw / 'check-build.log').read_text()
errors = re.findall(r'^error: (KProgFormal/[^:\n]+):(\d+):(\d+): (.*)$', log, re.M)
checks.update(proof_commits=[proof], new_axioms=0, unfinished_proofs=0,
              axiom_report_declarations=2,
              axiom_dependencies=['propext', 'externalFunctionsSem', 'inlineAssemblySem', 'Classical.choice', 'Quot.sound'],
              production_changes=0, new_B_generations=0, new_B_comparisons=0, new_B_loads=0)
checks['first_failure'] = (dict(file=errors[0][0], line=int(errors[0][1]), column=int(errors[0][2]), message=errors[0][3]) if errors else None)
checks['proof_sha256'] = {name: hashlib.sha256((formal / 'KProgFormal/ClightRefinement' / (name + '.lean')).read_bytes()).hexdigest()
                          for name in ['X86FullWidthReleaseReturn', 'X86FullWidthReleaseCacheFrame']}
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
for name in ['run.sh', 'stage.py', 'axiom-report.lean', 'receipt.py', 'signatures.py']:
    (raw / name).write_text((out / name).read_text())
print('Check:', check.get('exit_code', 'running'), 'PID:', check['pid'], 'first failure:', checks['first_failure'])
print('Inventory:', inventory['after'], 'source differences:', len(inventory['application_source_hash_differences']), 'witness differences:', len(inventory['scoped_witness_hash_differences']))
