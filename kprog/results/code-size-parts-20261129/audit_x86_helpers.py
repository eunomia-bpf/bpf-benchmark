"""Attribute captured helper call sites and direct versus indirect tail bodies."""
from pathlib import Path
import collections
import datetime
import json
import os
import re
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def direct_tail_regions(rows):
    """Recognize the frozen kernel emit_bpf_tail_call_direct sequence."""
    by_offset = {row['offset']: row for row in rows}
    regions = []
    for index, row in enumerate(rows):
        raw = bytes.fromhex(row['hex'])
        if len(raw) != 7 or not raw.startswith(b'\x48\x8b\x85'):
            continue
        start = row['offset']
        compare = by_offset.get(start + 7)
        branch = by_offset.get(start + 11)
        patch = by_offset.get(start + 13)
        increment = by_offset.get(start + 18)
        if not (compare and bytes.fromhex(compare['hex']) == b'\x48\x83\x38\x21' and
                branch and branch['text'].startswith('jae    0x') and branch['bytes'] == 2 and
                patch and patch['bytes'] == 5 and
                (patch['hex'] == '0f1f440000' or patch['hex'].startswith('e9')) and
                increment and increment['hex'] == '48830001'):
            continue
        end = int(branch['text'].split('0x')[-1], 16)
        target = by_offset.get(end - 5)
        if not target or target['bytes'] != 5 or not (
                target['hex'] == '0f1f440000' or target['hex'].startswith('e9')):
            continue
        site = dict(start=start, end=end, bytes=end - start,
                    preceding=rows[max(0, index - 4):index],
                    instructions=[r for r in rows if start <= r['offset'] < end],
                    source='arch/x86/net/bpf_jit_comp.c:emit_bpf_tail_call_direct')
        previous = rows[index - 1] if index else None
        if previous and (match := re.fullmatch(r'mov\s+edx,0x([0-9a-f]+)', previous['text'])):
            site['immediate_key'] = int(match[1], 16)
        elif previous and previous['text'] == 'xor    edx,edx':
            site['immediate_key'] = 0
        else:
            site['immediate_key'] = None
        assert sum(r['bytes'] for r in site['instructions']) == site['bytes']
        regions.append(site)
    return regions


def calls(rows, functions, plan, shared):
    names = collections.defaultdict(set)
    for helper in plan['helpers']:
        names[helper['addr']].add(helper['name'])
    for spec in plan['lookup_maps'] + plan['lookup_sites']:
        names[spec['target_addr']].add('lookup:' + spec['kind'] + ':' + str(spec.get('map_name')))
    output = []
    for row in rows:
        raw = bytes.fromhex(row['hex'])
        if not row['text'].startswith('call'):
            continue
        record = dict(instruction=row, target=None, names=[], kind='unresolved indirect call')
        if len(raw) == 5 and raw[0] == 0xe8:
            function = next(f for f in functions if f['offset'] <= row['offset'] < f['offset'] + f['bytes'])
            displacement = struct.unpack_from('<i', raw, 1)[0]
            target = (function['address'] + row['offset'] - function['offset'] + 5 + displacement) & ((1 << 64) - 1)
            record.update(target=target, names=sorted(names.get(target, [])), kind='unresolved direct call')
            if record['names']:
                record['kind'] = 'captured helper/lookup target'
            local = next((f for f in functions if f['address'] == target), None)
            if local:
                record.update(kind='captured JIT function', function=local)
            # A native image contains its local C functions inside one JIT function.
            native_local = next((s for s in shared
                if functions[0]['address'] + s['start'] == target), None)
            if native_local:
                record.update(kind='captured local C function', local_function=native_local)
        output.append(record)
    return output


def function_list(path):
    rows, offset = [], 0
    for line in path.read_text().splitlines():
        address, length = line.split()
        rows.append(dict(address=int(address, 16), offset=offset, bytes=int(length)))
        offset += int(length)
    return rows


def jit_small_inlines(rows, plan):
    raw = b''.join(bytes.fromhex(row['hex']) for row in rows)
    boundaries = {row['offset'] for row in rows} | {len(raw)}
    helpers = {h['name']: h['addr'] for h in plan['helpers']}
    cpu = helpers['__native_x86_this_cpu_off']
    output = []
    for key, ending in [('__native_x86_current_task', b'\x48\x8b\x40\x00'),
                        ('__native_x86_cpu_number', b'\x8b\x40\x00')]:
        template = (b'\x48\xc7\xc0' + struct.pack('<I', helpers[key] & 0xffffffff) +
                    b'\x65\x48\x03\x04\x25' + struct.pack('<I', cpu & 0xffffffff) + ending)
        for start in sorted(boundaries):
            end = start + len(template)
            if end in boundaries and raw.startswith(template, start):
                output.append(dict(start=start, end=end, bytes=len(template), name=key))
    return output


def branch_bytes(rows, region):
    branches = [row for row in rows if region['start'] <= row['offset'] < region['end']
                and row['text'].split()[0].startswith('j') and row['text'].split()[0] != 'jmp']
    return dict(conditional_instructions=branches, conditional_bytes=sum(row['bytes'] for row in branches))


def main():
    os.sched_setaffinity(0, {16, 18})
    stage = sys.argv[1]
    parts = json.loads((HERE / 'parts-v1.json').read_text())
    inventory = json.loads((HERE / 'inventory.json').read_text())
    decoded = json.loads((HERE / 'decoded.json').read_text())
    records = []
    for program in parts['programs']:
        app = program['app']
        if program['image'] == '518695727325':
            donor = ROOT / 'kprog/results/x86-run28-29-regressions-20261129/live-tracepoint-518'
            plan_path = next((donor / 'cache/831d2695ac92/7a88a1c55248ad2d').glob('*.link-plan.json'))
            functions = dict(jit=function_list(donor / 'progs/prog-705-generic_tracepo.funcs.txt'),
                             native=function_list(donor / 'progs/prog-706-generic_tracepo.funcs.txt'))
        else:
            cache = next(c for c in inventory['cache_inventory'] if c['cache_key'] == program['cache_key'])
            plan_path = ROOT / next(x['output'] for x in cache['retained'] if x['output'].endswith('link-plan.json'))
            original = next(p for p in decoded['programs'] if p['app'] == app)
            functions = dict(jit=original['original_code']['functions'], native=original['native_code']['functions'])
        plan = json.loads(plan_path.read_text())
        record = dict(app=app, image=program['image'], plan=str(plan_path.relative_to(ROOT)))
        for side in ('native', 'jit'):
            record[side + '_calls'] = calls(program[side]['labelled_instructions'], functions[side], plan,
                                           program[side]['shared_regions'] if side == 'native' else [])
        record['jit_direct_tail_regions'] = direct_tail_regions(program['jit']['labelled_instructions'])
        record['native_indirect_tail_regions'] = [r for r in program['native']['inline_regions']
            if 'indirect tail call (including cleanup)' in r['names']]
        record['native_small_inlines'] = [r for r in program['native']['inline_regions']
            if any(n.startswith('__native_x86_') for n in r['names'])]
        record['jit_small_inlines'] = jit_small_inlines(program['jit']['labelled_instructions'], plan)
        record['jit_indirect_tail_regions'] = [dict(r, **branch_bytes(program['jit']['labelled_instructions'], r))
            for r in program['jit']['inline_regions'] if 'kernel indirect tail call (including cleanup)' in r['names']]
        record['native_indirect_tail_regions'] = [dict(r, **branch_bytes(program['native']['labelled_instructions'], r))
            for r in record['native_indirect_tail_regions']]
        revised = collections.Counter()
        for row in program['jit']['labelled_instructions']:
            category = row['category']
            if category != 'local_subprograms' and any(
                    r['start'] <= row['offset'] and row['offset'] + row['bytes'] <= r['end']
                    for r in record['jit_direct_tail_regions'] + record['jit_small_inlines']):
                category = 'identified_inline_helpers'
            revised[category] += row['bytes']
        assert sum(revised.values()) == program['jit']['total']
        record['jit_revised_parts_with_direct_tail_and_small_inlines'] = dict(revised)
        records.append(record)
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        programs=records,
        limits=['Static call-site counts/bytes, not dynamic invocation or timing counts.',
                'Helpers resolve only by same-capture plan addresses; unresolved calls remain visible.',
                'JIT function VMAs are applied separately to concatenated subprograms.',
                'Direct tail calls use live kernel poke slots; native indirect bodies retain live bounds/slot/null checks.',
                'Region sizes include cleanup and may differ in shared call-site layout; no per-call performance saving is inferred.',
                'Original parts-v1 evidence remains unchanged; revised JIT labels add identified direct tail and current-task/CPU regions.',
                'Measurement only: no production, runtime, image, flags or benchmark change.'])
    with (HERE / (stage + '.json')).open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    lines = ['# Captured x86 helper and tail-call counterparts', '',
        'Static sites and physical region bytes only; unresolved targets stay in the JSON.', '',
        '| App / image | JIT direct tail sites / B | Native indirect tail sites / B | JIT current-task/CPU sites / B | Native current-task/CPU sites / B |',
        '|---|---:|---:|---:|---:|']
    for r in records:
        direct, indirect, small, jit_small = r['jit_direct_tail_regions'], r['native_indirect_tail_regions'], r['native_small_inlines'], r['jit_small_inlines']
        lines.append(f'| {r["app"]} / {r["image"]} | {len(direct)} / {sum(x["bytes"] for x in direct)} | '
                     f'{len(indirect)} / {sum(x["end"]-x["start"] for x in indirect)} | '
                     f'{len(jit_small)} / {sum(x["bytes"] for x in jit_small)} | '
                     f'{len(small)} / {sum(x["end"]-x["start"] for x in small)} |')
    with (HERE / (stage + '.md')).open('x') as stream:
        stream.write('\n'.join(lines) + '\n')
    print(json.dumps([dict(app=r['app'], direct_tail_keys=[x['immediate_key'] for x in r['jit_direct_tail_regions']],
        resolved_calls=sum(bool(c['names']) for c in r['jit_calls']), unresolved_calls=sum(not c['names'] and c['kind'].startswith('unresolved') for c in r['jit_calls'])) for r in records]), flush=True)


if __name__ == '__main__':
    main()
