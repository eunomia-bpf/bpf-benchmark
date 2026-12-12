"""Associate completed AArch64 observations with exact request-input twins."""
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0, '/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex

raw = Path('/workspaces/kprog-raw/cxa-countinit')
cohort = list(csv.reader(Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(), delimiter='\t'))
indexed = list(csv.DictReader(vindex.INDEX.open(), delimiter='\t'))
accepted = {r['request'] for r in indexed if r['verdict'] == 'accepted'}
records = []
for task, post in [('cxa-count15', 'post-5sOQk2'), ('cxa-count15', 'post-Z9ztjU'),
                   ('cxa-event65', 'post-3JT6pR'), ('cxa-event65', 'post-7d0EC6'),
                   ('cxa-ret66', 'post-fSeJSO')]:
    suffix = '/' + task + '/verdicts-priority72-' + post + '/'
    matches = [r for r in indexed if suffix in r['log'] and r['verdict'] == 'refused']
    if not matches:
        records.append(dict(task=task, post=post, status='completed indexed observation absent'))
        continue
    representative = matches[-1]
    row = next(r for r in cohort if r[0] + '-' + r[2] == representative['request'])
    obj = Path(representative['object'])
    artifact = json.loads((obj.parent / 'artifacts.json').read_text())
    generation = json.loads((obj.parent / 'gen.json').read_text())
    context = json.loads(representative['context'])
    family = dict(task=task, post=post, producer_commit=generation['source_commit'],
                  object=str(obj), log=representative['log'], verdict='refused', twins=[])
    for twin in cohort:
        key = twin[0] + '-' + twin[2]
        if (key in accepted or twin[3] != row[3]
                or Path(twin[4]).read_bytes() != Path(row[4]).read_bytes()
                or Path(twin[5]).read_bytes() != Path(row[5]).read_bytes()):
            continue
        prior = [r for r in indexed if r['request'] == key]
        if not prior:
            family['twins'].append(dict(request=key, status='recorded context absent'))
            continue
        reference = json.loads(prior[-1]['context'])
        candidate = vindex.request_context(twin, artifact, context['verify_b_sha256'],
                                          reference['inner_shapes'], context['globals'])
        if vindex.load_inputs(candidate) != vindex.load_inputs(context):
            family['twins'].append(dict(request=key, status='different recorded load inputs'))
            continue
        observation = vindex.add(obj, candidate, 'refused', representative['log'], 'cxa-countinit')
        family['twins'].append(dict(request=key, observation=observation))
    records.append(family)
    (raw / 'harvest.json').write_text(json.dumps(records, indent=2) + '\n')
    print(post, 'associated', sum('observation' in r for r in family['twins']),
          'new', sum(r.get('observation', {}).get('added', False) for r in family['twins']), flush=True)
