from pathlib import Path
import bisect
import collections
import gzip
import json
import re
import tarfile

R = Path(__file__).resolve().parent
archive = R / 'aframe115-diagnostic-result.tar.gz'
out = R / 'diagnostic'
out.mkdir(exist_ok=True)
with tarfile.open(archive) as tar:
    for member in tar:
        assert member.isfile() and '/' not in member.name
        target = out / member.name
        with tar.extractfile(member) as source, target.open('wb') as dest:
            while chunk := source.read(1024 * 1024):
                dest.write(chunk)
        target.chmod(member.mode)

pattern = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts = collections.Counter()
instructions = {}
log = out / 'full-state.log.gz'
with gzip.open(log, 'rt', errors='replace') as stream:
    for line in stream:
        match = pattern.match(line)
        if match:
            index = int(match[1])
            counts[index] += 1
            instructions.setdefault(index, line.split(';')[0].strip())

lines = json.loads((R / 'btf-lines.json').read_text())
main = [row for row in lines if row['section'] != '.text']
offsets = [row['B'] for row in main]
def source(index):
    position = bisect.bisect_right(offsets, index) - 1
    return main[position] if position >= 0 else None

iterator_points = [row['B'] for row in main if 'bpf_for(' in row['text']]
iterator_windows = sorted({index for start in iterator_points
                           for index in range(start, start + 90)
                           if index in counts})
selected = set(range(13807, 13845))
selected.update(index for index, count in counts.most_common(24))
selected.update(index for index, count in
                collections.Counter({i: counts[i] for i in iterator_windows}).most_common(24))
values = collections.defaultdict(collections.Counter)
samples = collections.defaultdict(list)
with gzip.open(log, 'rt', errors='replace') as stream:
    for line in stream:
        match = pattern.match(line)
        if not match or int(match[1]) not in selected:
            continue
        index = int(match[1])
        state = line.split(';', 1)[1].strip() if ';' in line else ''
        if state and len(samples[index]) < 3 and state not in samples[index]:
            samples[index].append(state)
        fields = list(tokens.finditer(state))
        for j, field in enumerate(fields):
            end = fields[j+1].start() if j+1 < len(fields) else len(state)
            value = state[field.end():end].strip()
            value = re.sub(r' refs=\d+', '', re.sub(r'id=\d+,?', '', value))
            values[index, field[1]][value] += 1

report = {'diagnostic_only': True, 'indexed_verdict_unchanged': True,
          'instruction_visits': sum(counts.values()),
          'distinct_instructions': len(counts),
          'hottest': [{'B': i, 'visits': n, 'source': source(i)}
                      for i, n in counts.most_common(24)],
          'selected': []}
for index in sorted(selected):
    registers = {}
    for (i, register), counter in values.items():
        if i != index:
            continue
        registers[register] = {'distinct': len(counter),
                              'common': counter.most_common(5),
                              'first': list(counter)[:3],
                              'last': list(counter)[-3:]}
    report['selected'].append({'B': index, 'visits': counts[index],
                               'instruction': instructions.get(index),
                               'source': source(index),
                               'registers': registers,
                               'sample_states': samples[index]})
(R / 'histogram.json').write_text(json.dumps(report, indent=2) + '\n')
(R / 'instruction-counts.tsv').write_text('B\tvisits\n' + ''.join(
    f'{i}\t{n}\n' for i, n in sorted(counts.items())))
print('captured visits', report['instruction_visits'], 'distinct instructions', len(counts))
for index, count in counts.most_common(8):
    print('B', index, 'visits', count, 'source', source(index)['text'].strip()[:110])
for row in report['selected']:
    if row['B'] in (13807, 13815, 13819, 13820, 13821, 13822):
        print('B', row['B'], 'visits', row['visits'], 'dimensions',
              {k: v['distinct'] for k, v in row['registers'].items()})
