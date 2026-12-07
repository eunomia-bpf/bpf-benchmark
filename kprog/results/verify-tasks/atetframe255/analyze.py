"""Analyze the retained instruction capture without generating or loading B."""
from pathlib import Path
import bisect, collections, gzip, hashlib, json, re

RAW = Path('/workspaces/kprog-raw/atetframe255')
CAPTURE = RAW / 'capture'
PREVIOUS = Path('/workspaces/repository/kprog/results/verify-tasks/atetframe253')
record = json.loads(Path('/workspaces/kprog-raw/atetframe250/load-results.json').read_text())[0]
mapping = json.loads((PREVIOUS / 'source-map.json').read_text())
identity = json.loads((CAPTURE / 'identity.json').read_text())
counters = json.loads((CAPTURE / 'counters.json').read_text())
assert hashlib.sha256(Path(record['B']).read_bytes()).hexdigest() == mapping['B_sha256'] == identity['B_sha256']
status_pattern = re.compile(r'^(?:# )?DIAGNOSTIC_STATUS:0\r?$', re.M)
assert status_pattern.search('# DIAGNOSTIC_STATUS:0\r\n')
assert status_pattern.search('DIAGNOSTIC_STATUS:0\n')
assert not status_pattern.search('DIAGNOSTIC_STATUS:2\n')
assert not status_pattern.search('trap \'printf "DIAGNOSTIC_STATUS:0\\n"\' EXIT\n')
status_ok = bool(status_pattern.search((CAPTURE / 'guest.log').read_text(errors='replace')))
trace_stats = (CAPTURE / 'trace-stats.txt').read_text()
losses = [int(line.split(':', 1)[1]) for line in trace_stats.splitlines()
          if line.startswith(('overrun:', 'commit overrun:', 'dropped events:'))]
coverage = (status_ok and identity['failure'] is None and counters['total'] == 16777217
            and counters['first_sequence'] == 0 and counters['last_sequence'] == 16777216
            and counters['sequence_gaps'] == 0 and len(losses) == 6 and not any(losses))
assert coverage
counts = {int(k): v for k, v in counters['counts'].items()}
assert sum(counts.values()) == counters['total'] and max(counts) < mapping['total_slots']
rows = mapping['sections'][mapping['main']]
starts = [r['B'] for r in rows]
def location(n):
    return dict(rows[bisect.bisect_right(starts, n) - 1], B=n)
regions = collections.Counter()
for n, count in counts.items():
    loc = location(n)
    regions[loc.get('P', 'unmapped')] += count
full = collections.defaultdict(collections.Counter)
partial = collections.defaultdict(collections.Counter)
standalone = collections.defaultdict(collections.Counter)
terminal = []
with gzip.open(CAPTURE / 'full-state.log.gz', 'rt', errors='replace') as f:
    for line in f:
        m = re.match(r'^from (\d+) to (\d+)(?: \(speculative execution\))?: (R\d.*)', line)
        if m and 7400 <= int(m[2]) < 8700:
            full[int(m[2])][m[3].strip()] += 1
        m = re.match(r'^(\d+): \([0-9a-f]{2}\).*?; (.*)', line)
        if m and 8016 <= int(m[1]) <= 8286:
            partial[int(m[1])][m[2].strip()] += 1
        m = re.match(r'^(\d+): (R\d.*)', line)
        if m and int(m[1]) in [8168, 8194]:
            standalone[int(m[1])][m[2].strip()] += 1
        if re.search(r'processed \d+ insns|stack depth|BPF program is too large', line):
            terminal.append(line.strip())
def fields(state):
    pieces = re.split(r'\b(R\d+(?:_[wl])?|fp-\d+)=', state)
    return {pieces[i]: pieces[i+1].strip() for i in range(1, len(pieces), 2)}
checkpoints = []
projections = {}
for n in [8006, 8078]:
    values = collections.defaultdict(collections.Counter)
    for state, multiplicity in full[n].items():
        for key, value in fields(state).items():
            values[key][value] += multiplicity
    varying = {key: {'distinct': len(v), 'most_common': v.most_common(8)}
               for key, v in values.items() if len(v) > 1}
    assert set(varying) == {'fp-192', 'fp-232', 'fp-312'}
    projections[n] = {tuple(fields(state)[key] for key in sorted(varying)) for state in full[n]}
    normalized = {tuple((key, value) for key, value in fields(state).items() if key not in varying)
                  for state in full[n]}
    assert len(full[n]) == len(projections[n]) == 943 and len(normalized) == 1
    checkpoints.append({'B': n, 'source': location(n), 'complete_state_records': sum(full[n].values()),
                        'distinct_complete_states': len(full[n]), 'varying_fields': varying,
                        'remaining_field_signatures': len(normalized)})
assert projections[8006] == projections[8078]
prior = json.loads((PREVIOUS / 'instruction-evidence.json').read_text())
reaching = json.loads((RAW / 'slot312-reaching-definitions.json').read_text())
report = {'request': record['key'], 'source_commit': record['source_commit'],
          'verify_commit': record['verify_commit'], 'B_sha256': mapping['B_sha256'],
          'retained_ordinary_verdict': record['status'],
          'coverage': {'complete': coverage, 'total_visits': counters['total'],
                       'first_sequence': counters['first_sequence'], 'last_sequence': counters['last_sequence'],
                       'sequence_gaps': counters['sequence_gaps'], 'trace_loss_counters': losses,
                       'diagnostic_status_zero': status_ok, 'original_identity': identity,
                       'parser_correction': 'Allow the shell prompt prefix on the actual DIAGNOSTIC_STATUS line.'},
          'top_regions': [{'P': p, 'visits': count, 'native': next((r.get('native') for r in rows if r.get('P') == p), None)}
                          for p, count in regions.most_common(3)],
          'prior_B_comparison': prior['prior_B_comparison'],
          'restore_checkpoints': checkpoints,
          'standalone_restore_states': {str(n): {'records': sum(c.values()), 'distinct': len(c), 'values': c.most_common()}
                                       for n, c in standalone.items()},
          'partial_restore_comment_distinct_max': max(map(len, partial.values())),
          'same_separating_signatures_at_both_checkpoints': True,
          'fp312_reaching_direct_writes': reaching,
          'diagnostic_terminal_lines': terminal[-3:],
          'scope': 'Visits cover the complete diagnostic. States cover the retained rotating tail only. Direct reaching writes do not resolve indirect aliases or source value ownership.',
          'archive': '/workspaces/kprog-raw/atetframe253/atetframe253-diagnostic-result.tar.gz',
          'archive_sha256': hashlib.sha256(Path('/workspaces/kprog-raw/atetframe253/atetframe253-diagnostic-result.tar.gz').read_bytes()).hexdigest()}
(RAW / 'instruction-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
print('coverage', coverage, 'visits', counters['total'], 'gaps', counters['sequence_gaps'])
print('top regions', [(r['P'], r['visits']) for r in report['top_regions']])
print('complete states', [(r['B'], r['distinct_complete_states']) for r in checkpoints])
print('separating fields', [(k, v['distinct']) for k, v in checkpoints[0]['varying_fields'].items()])
