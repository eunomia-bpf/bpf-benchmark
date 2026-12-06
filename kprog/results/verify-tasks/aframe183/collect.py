"""Collect aframe180's completed verdicts and bind them to retained inputs."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import csv
import gzip
import hashlib
import json
import re
import shutil
import subprocess

ROOT = Path('/workspaces/repository')
OLD = Path('/workspaces/kprog-raw/aframe180')
RAW = Path('/workspaces/kprog-raw/aframe183')
DEST = ROOT / 'kprog/results/verify-tasks/aframe183'
DEST.mkdir(parents=True, exist_ok=True)
records = json.loads((OLD / 'records.json').read_text())
before = json.loads((OLD / 'before.json').read_text())
jobs = json.loads((OLD / 'jobs.json').read_text())
mapped = {x['request']: x for x in json.loads((RAW / 'source-map.json').read_text())}
assert len(mapped) == 17
assert set(records) == set(before['selected'])
assert all(job['collected'] for job in jobs)
assert (OLD / 'driver.done').read_text().strip() == 'complete'
assert not set(before['selected']) & set(before['retained_acceptances'])
summary = {line.split('\t')[0]: line.split('\t') for line in (RAW / 'vlog-summary.tsv').read_text().splitlines()}
evidence = []
for request, record in records.items():
    item = dict(request=request, app=record['app'], source_commit=record['source_commit'],
                verify_commit=record['verify_commit'], status=record['status'], mode=record.get('mode'))
    if record['status'] == 'generation-error':
        generation_log = Path(record['generation']).parent / 'generation.log'
        command = next(json.loads(line) for line in generation_log.read_text().splitlines()
                       if line.startswith('{"command": ["opt-18"'))
        item.update(stage='opt-18 -passes=function(simplifycfg),default<O2>',
            exit_status=command['returncode'], message=command['stderr'].splitlines()[:2],
            generation_log=str(generation_log), generation=record['generation'],
            P_entry=json.loads(Path(record['generation']).read_text())['entry'])
        assert 'out of memory' in command['stderr']
    else:
        B = Path(record['B'])
        assert hashlib.sha256(B.read_bytes()).hexdigest() == record['B_sha256']
        index = record['index']
        assert index['verdict'] == record['status'] == 'refused'
        if record['mode'] == 'one-changed-B-load':
            assert record['claim_rc'] == 1 and index['added']
        else:
            assert record['mode'] == 'retained-index' and record['claim_rc'] == 0
        log = Path(record['log'])
        load = json.loads(Path(str(log).replace('.log.gz', '.json')).read_text())
        assert load['status'] == 'refused'
        parts = summary[str(log)]
        instruction = int(parts[2][1:])
        lines = gzip.open(log, 'rt').read().splitlines()
        at = next(i for i in range(len(lines)-1, -1, -1) if re.match(rf'^{instruction}: ', lines[i]))
        context = lines[max(0, at-3):at+1]
        item.update(B=str(B), B_sha256=record['B_sha256'], B_digest=index['B_digest'],
            index_key=index['key'], index_request=index['request'], log=str(log),
            comparison=record['comparison'], processed=int(parts[4].split('=')[1]),
            B_instruction=instruction, message=parts[3], instruction_context=context,
            cause='processing-limit' if 'Processed 16777217' in parts[3] else 'value-interval-bound',
            source_mapping=mapped[request])
    evidence.append(item)
rows = {key: value.split('\t') for key, value in before['requests'].items()}
accepted_before = set(before['retained_acceptances'])
accepted_after = accepted_before | {key for key, value in records.items() if value['status'] == 'accepted'}
with (DEST / 'counts.tsv').open('w') as stream:
    writer = csv.writer(stream, delimiter='\t')
    writer.writerow(['application', 'before_accepted', 'after_accepted', 'total'])
    for app in sorted({row[1] for row in rows.values()}):
        keys = {key for key, row in rows.items() if row[1] == app}
        writer.writerow([app, len(keys & accepted_before), len(keys & accepted_after), len(keys)])
    writer.writerow(['all', len(accepted_before), len(accepted_after), len(rows)])
with (DEST / 'programs.tsv').open('w') as stream:
    fields = ['request', 'status', 'mode', 'B_instruction', 'processed', 'cause', 'P_instruction', 'entry', 'B', 'log']
    writer = csv.DictWriter(stream, fieldnames=fields, delimiter='\t', extrasaction='ignore')
    writer.writeheader()
    for item in evidence:
        row = dict(item)
        if item.get('source_mapping'):
            row['P_instruction'] = item['source_mapping']['mapping']['P'] or 'unmapped'
            row['entry'] = item['source_mapping']['entry']
        else:
            row['entry'] = item['P_entry']
        writer.writerow(row)
(DEST / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2)+'\n')
audit = dict(time=datetime.now(timezone.utc).isoformat(), source_commit=(OLD / 'source-commit.txt').read_text().strip(),
    verify_commit=(OLD / 'verify-commit.txt').read_text().strip(),
    predecessor_receipts=['94fe163b2d','36e0d6534f','1f88424f07','795a87476e'],
    selection_count=len(records), batches=len(jobs), batches_collected=sum(x['collected'] for x in jobs),
    states=dict(Counter(x['status'] for x in records.values())),
    new_loads_in_aframe180=sum(x.get('mode')=='one-changed-B-load' for x in records.values()),
    new_loads_in_aframe183=0, generation_in_aframe183=0, new_claims_in_aframe183=0,
    retained_index_reuses=sum(x.get('mode')=='retained-index' for x in records.values()),
    mapped_refusals=len(mapped), exact_source_line_matches=sum(x['mapping']['line_matches'] for x in mapped.values()),
    P_mappings=sum(bool(x['mapping']['P']) for x in mapped.values()),
    before_accepted=len(accepted_before), after_accepted=len(accepted_after), total=len(rows),
    pending_jobs=[], excluded_reservations=before['excluded_reservations'])
(DEST / 'audit.json').write_text(json.dumps(audit, indent=2)+'\n')
for name in ['vlog-summary.tsv','source-map.json','map_source.py','collect.py','map-source.log','map-source-2.log']:
    shutil.copy2(RAW / name, DEST / name)
for name in ['records.json','jobs.json','generate.rc','driver.log']:
    shutil.copy2(OLD / name, DEST / name)
print('collection',json.dumps(audit,sort_keys=True))
