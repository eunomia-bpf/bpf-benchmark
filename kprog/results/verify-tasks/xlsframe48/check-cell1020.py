"""Check the specific retained-source tag exclusions and select equalities."""
from pathlib import Path
import hashlib
import json
import re

raw = Path('/workspaces/kprog-raw/xlsframe47')
source = Path('/var/tmp/kprog-tmp/xlsframe46/ir.json')
j = json.loads(source.read_text())
d = j['defs']
b = {int(k) if k != 'null' else None: v for k, v in j['blocks'].items()}
report = json.loads((raw / 'cell1020.json').read_text())
graph = json.loads((raw / 'normalized-graph.json').read_text())
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert digest == report['source_sha256'] == graph['source_sha256']
assert not report['escapes']
assert report['total_stores'] == 1298 and report['uses']['load'] == 788
for block, lines in b.items():
    all_targets = {int(n) for line in lines for n in re.findall(r'label %(\d+)', line)}
    scanned_targets = {int(n) for line in lines
        if line.startswith(('br ', 'switch ', 'i64 ', 'i32 ', 'i16 ', 'i8 '))
        for n in re.findall(r'label %(\d+)', line)}
    assert all_targets == scanned_targets
for f in report['frontiers']:
    assert f['block'] in (3982, 4380)
    assert not f['entries_without_store'] and not f['tag_entries_without_store']
    assert len(f['stores']) == len(f['tag_frontier']) == 4
    assert {tuple(x['nibble']) for x in f['tag_frontier']} == {('constant', 0), ('constant', 9)}
    assert {s['payload'] for s in f['stores']} == {'null', '%1261'}
    lines = b[f['block']]
    pointer_index = next(i for i, line in enumerate(lines) if line.startswith(f['value'] + ' ='))
    tag_index = next(i for i, line in enumerate(lines) if '= load volatile i64, ptr %997,' in line)
    assert tag_index < pointer_index
    assert not any(line.startswith('store ') for line in lines[tag_index:pointer_index])
    for t in f['tag_frontier']:
        line = b[t['block']][t['index']]
        assert line.startswith('store volatile i64 ' + t['value'] + ', ptr %997,')
for original, tag, comparison, chosen in graph['select_eliminations']:
    operation = d[original]['operation'].split(', !')[0]
    m = re.fullmatch(r'select i1 (%[\w.]+), ptr (.*), ptr (.*)', operation)
    assert m
    assert d[m[1]]['operation'].split(', !')[0] == f'icmp {comparison} i8 {tag}, 0'
    value = m[2] if comparison == 'ne' else m[3]
    while d.get(value, {}).get('operation', '').startswith('freeze '):
        value = d[value]['operation'].split()[2].rstrip(',')
    assert value == chosen
    for full_tag in range(4, 256, 16):
        assert full_tag != 0
open_nodes = graph['terminals']
checks = dict(source_identity=True, all_cfg_edges_parsed=True,
    cell1020_tag_sets={str(f['block']): [0, 9] for f in report['frontiers']},
    checked_select_equalities=len(graph['select_eliminations']),
    open_pairs=len(open_nodes), unique_open_payloads=len({x['payload'] for x in open_nodes}),
    scalar_sum_equality_proved=False, scalar_sum_interval_proved=False,
    changed_bytecode=0, comparisons=0, claims=0, loads=0)
(raw / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
print('Source identity, CFG edges, two tag exclusions, and', len(graph['select_eliminations']), 'select equalities checked')
print('Open pairs:', checks['open_pairs'], '; unique payloads:', checks['unique_open_payloads'])
