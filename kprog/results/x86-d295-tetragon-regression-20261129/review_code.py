"""Check retained entry bytes and preserve the limit of the startup capture."""
from pathlib import Path
import datetime
import json
import os
import struct
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def normalized(row):
    raw = Path(row['blob']).read_bytes()
    base = next(s['percpu_base_addr'] for s in row['plan']['lookup_sites']
                if s['percpu_base_addr'])
    # The captured get_current_task sequence also embeds current_task, located
    # 16 bytes before this_cpu_off in both captured kernel symbol layouts.
    replacements = []
    for delta in [0, -16]:
        needle = struct.pack('<I', (base + delta) & 0xffffffff)
        offsets = [i for i in range(len(raw) - 3) if raw[i:i+4] == needle]
        replacements.append(dict(symbol='this_cpu_off' if delta == 0 else 'current_task',
                                 address=base+delta, offsets=offsets))
    result = bytearray(raw)
    for item in replacements:
        for offset in item['offsets']:
            result[offset:offset+4] = struct.pack('<I', 0x70000000 + item['address'] - base)
    return bytes(result), replacements


def calls(row):
    def target(address):
        helpers = sorted(h['name'] for h in row['plan']['helpers'] if h['addr'] == address)
        shapes = sorted({(s['kind'], s['key_offset']) for s in row['plan']['lookup_maps']
                         if s['target_addr'] == address})
        return dict(helpers=helpers, lookup_shapes=shapes)
    return [dict(offset=c['offset'], target=target(c['target'])) for c in row['calls']]


def symbols(raw):
    return {int(words[0], 16): words[2] for line in raw.splitlines()
            if len(words := line.split()) >= 3}


def old_symbols(member):
    parts = sorted((ROOT/'kprog/results/native-local-data-20261128/retry-closed').glob('check.tar.zst.part-*'))
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    with (HERE/'old-symbols.stderr').open('xb') as error:
        decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE, stderr=error)
        cat.stdout.close()
        found = None
        with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
            for item in archive:
                if item.name == member:
                    found = symbols(archive.extractfile(item).read().decode())
        decoder.stdout.close()
        codes = [cat.wait(), decoder.wait()]
    if any(codes) or found is None:
        raise RuntimeError(('old kernel symbol capture', member, codes))
    return found, list(map(str, parts))


def main():
    os.sched_setaffinity(0, {16, 18})
    data = json.loads((HERE/'bindings.json').read_text())
    old = [r for r in data['old'] if r.get('entry') == 'generic_kprobe_event']
    new = [r for r in data['current'] if r.get('entries') == ['generic_kprobe_event']]
    old_member = old[0]['provenance']['proof_member'].split('/linkcache/')[0]+'/kallsyms.txt'
    old_names, parts = old_symbols(old_member)
    new_symbols = Path(new[0]['proof']).parents[2]/'kallsyms.txt'
    new_names = symbols(new_symbols.read_text())
    comparisons = []
    for a in old:
        for b in new:
            aa, ab = normalized(a)
            ba, bb = normalized(b)
            comparisons.append(dict(before=a['blob'], after=b['blob'],
                raw_changed_offsets=[i for i, (x, y) in enumerate(zip(
                    Path(a['blob']).read_bytes(), Path(b['blob']).read_bytes())) if x != y],
                before_bindings=ab, after_bindings=bb,
                bytes_equal_after_recorded_symbol_rebinding=aa == ba,
                call_target_classes_equal=calls(a) == calls(b), before_calls=calls(a), after_calls=calls(b),
                before_symbol_targets=[dict(offset=c['offset'], name=old_names[c['target']]) for c in a['calls']],
                after_symbol_targets=[dict(offset=c['offset'], name=new_names[c['target']]) for c in b['calls']])))
    timing = json.loads((HERE/'comparison.json').read_text())
    lengths = []
    instances = []
    for group in timing['native_tag_comparison']:
        lengths.append(dict(key=group['key'], **{
            side: sorted({x['bytes_jited'] for x in group[side]['rows']}) if group[side] else None
            for side in ['before', 'after']}))
        if group['key'][:3] != [2, 'generic_kprobe_', '93c5f592a9cdde6a']:
            continue
        for side in ['before', 'after']:
            instances.append(dict(side=side, rows=[dict(id=x['id'], calls=x['run_cnt_delta'],
                time_ns=x['run_time_ns_delta'], ns_per_call=x['run_time_ns_delta']/x['run_cnt_delta'],
                installation=x['installation']) for x in group[side]['rows'] if x['run_cnt_delta']]))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        kprobe_comparisons=comparisons, all_group_lengths=lengths, active_kprobe_instances=instances,
        symbol_provenance=dict(old_archive=parts, old_member=old_member, current=str(new_symbols)),
        scope=[
            'Retained functional caches are separate executions from the timed cases.',
            'Symbol rebinding is explicit; this does not mask instructions, map patch sites, or call-target classes.',
            'Lookup target classes identify descriptor kind and key offset, not exact kernel function identity.',
            'The current startup snapshot has only 25 plans and lacks the hot tracepoint; no equality claim for its body or tail callees follows.',
            'Equal entry code does not establish equal runtime map state or tail-call work.'])
    with (HERE/'code-review.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(pairs=len(comparisons), byte_equal=[r['bytes_equal_after_recorded_symbol_rebinding']
          for r in comparisons], call_classes_equal=[r['call_target_classes_equal'] for r in comparisons])))


if __name__ == '__main__':
    main()
