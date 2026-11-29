"""Measure physical code parts from retained installed x86 captures only."""
from pathlib import Path
import collections
import datetime
import json
import os
import re
import struct
import subprocess
import sys
from elftools.elf.elffile import ELFFile
from decode_x86 import masked_matches

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def add_rax(value):
    return b'\x48\x83\xc0' + bytes([value]) if value <= 127 else b'\x48\x05' + struct.pack('<I', value)


def array_template(spec):
    size, offset = spec['elem_size'], spec['value_offset']
    if size in (1, 2, 4, 8):
        body = b'\x48\x8d\x84' + bytes([((size.bit_length() - 1) << 6) | 7]) + struct.pack('<I', offset)
    else:
        if size > 0 and size & (size - 1) == 0:
            body = b'\x48\xc1\xe0' + bytes([size.bit_length() - 1])
        else:
            body = b'\x48\x69\xc0' + struct.pack('<I', size)
        body += b'\x48\x01\xf8' + (add_rax(offset) if offset else b'')
    if spec['kind'] in ('array_of_maps', 'percpu_array'):
        body += b'\x48\x8b\x00'
    if spec['kind'] == 'percpu_array':
        body += b'\x65\x48\x03\x04\x25' + struct.pack('<I', spec['percpu_base_addr'] & 0xffffffff)
    body += b'\xeb\x02'
    limit = spec['max_entries']
    compare = b'\x83\xf8' + bytes([limit]) if limit <= 127 else b'\x3d' + struct.pack('<I', limit)
    return b'\x8b\x06' + compare + b'\x73' + bytes([len(body)]) + body + b'\x31\xc0'


def lookup_postprocess(spec):
    kind = spec['kind']
    if kind not in ('hash', 'hash_of_maps', 'percpu_hash', 'lru_hash'):
        return None
    body = add_rax(spec['key_offset'])
    if kind == 'hash_of_maps':
        body += b'\x48\x8b\x00'
    elif kind == 'percpu_hash':
        body += b'\x48\x8b\x00\x65\x48\x03\x04\x25' + struct.pack('<I', spec['percpu_base_addr'] & 0xffffffff)
    elif kind == 'lru_hash':
        offset = struct.pack('<I', spec['value_offset'])
        body = b'\x80\xb8' + offset + b'\x00\x75\x07\xc6\x80' + offset + b'\x01' + body
    return b'\x48\x85\xc0\x74' + bytes([len(body)]) + body


def decode(path, folder, name):
    result = subprocess.run(['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64',
                             '-M', 'intel', '--insn-width=15', str(path)], text=True, capture_output=True)
    (folder / (name + '.dis')).write_text(result.stdout)
    (folder / (name + '.stderr')).write_text(result.stderr)
    result.check_returncode()
    rows = []
    for line in result.stdout.splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s*\t((?:[0-9a-f]{2} ?)+)\s*\t(.*)$', line)
        if match:
            raw = bytes.fromhex(match[2])
            rows.append(dict(offset=int(match[1], 16), bytes=len(raw), hex=raw.hex(), text=match[3].strip()))
    assert sum(row['bytes'] for row in rows) == path.stat().st_size
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                instructions=rows)


def helper_ranges(code, plan, native):
    raw = (ROOT / code['path']).read_bytes()
    boundaries = {i['offset'] for i in code['instructions']} | {len(raw)}
    ranges = {}

    def add(start, end, name):
        if start in boundaries and end in boundaries and end > start:
            ranges.setdefault((start, end), set()).add(name)

    if native:
        helpers = {h['name']: h['addr'] for h in plan['helpers']}
        cpu = helpers.get('__native_x86_this_cpu_off')
        templates = []
        for spec in plan['lookup_maps'] + plan['lookup_sites']:
            if spec['kind'] in ('array', 'percpu_array', 'array_of_maps'):
                templates.append((array_template(spec), 'array lookup:' + str(spec.get('map_name', spec.get('name')))))
        if cpu is not None:
            for key, ending in [('__native_x86_current_task', b'\x48\x8b\x00'),
                                ('__native_x86_cpu_number', b'\x8b\x40\x00')]:
                if key in helpers:
                    templates.append((b'\x48\xc7\xc0' + struct.pack('<I', helpers[key] & 0xffffffff) +
                        b'\x65\x48\x03\x04\x25' + struct.pack('<I', cpu & 0xffffffff) + ending, key))
        for template, name in templates:
            for start in boundaries:
                if raw.startswith(template, start):
                    add(start, start + len(template), name)
        for relocation in code['native_relocations']:
            if relocation['kind'] != 1:
                continue
            start = code['payload_start'] + relocation['offset'] + 5
            for spec in plan['lookup_maps'] + plan['lookup_sites']:
                template = lookup_postprocess(spec)
                if (template and spec['target_addr'] == relocation['target'] and
                        raw.startswith(template, start)):
                    add(start, start + len(template), 'lookup result:' + spec['kind'])
    # The JBE's common out label bounds the entire indirect tail-call body,
    # including its native private-frame and tail-counter cleanup.
    for row in code['instructions']:
        start = row['offset']
        if native and raw.startswith(b'\x89\xd2\x39\x96', start) and raw[start + 8:start + 10] == b'\x0f\x86':
            end = start + 14 + struct.unpack_from('<i', raw, start + 10)[0]
            if raw[end - 2:end] == b'\xff\xe1':
                add(start, end, 'indirect tail call (including cleanup)')
        elif not native and raw.startswith(b'\x89\xd2\x39\x56', start) and raw[start + 5:start + 6] == b'\x76':
            end = start + 7 + struct.unpack_from('<b', raw, start + 6)[0]
            if end <= len(raw):
                add(start, end, 'kernel indirect tail call (including cleanup)')
        if not native:
            text = re.sub(r'\s+', ' ', row['text'])
            if text != 'mov eax,DWORD PTR [rsi+0x0]':
                continue
            by_offset = {i['offset']: i for i in code['instructions']}
            compare = by_offset.get(start + row['bytes'])
            if not compare or not compare['text'].startswith('cmp    rax,'):
                continue
            branch = by_offset.get(compare['offset'] + compare['bytes'])
            if not branch or not branch['text'].startswith('jae    0x'):
                continue
            null = int(branch['text'].split('0x')[-1], 16)
            if raw[null:null + 2] != b'\x31\xc0' or raw[null - 2:null] != b'\xeb\x02':
                continue
            prev = next((i for i in code['instructions'] if i['offset'] + i['bytes'] == start), None)
            if prev and prev['text'].startswith('add    rdi,'):
                add(prev['offset'], null + 2, 'kernel array/percpu lookup generator')
    return [dict(start=a, end=b, names=sorted(names)) for (a, b), names in sorted(ranges.items())]


def account(code, plan, native, body=None, shared=None):
    rows = code['instructions']
    ranges = helper_ranges(code, plan, native)
    shared = shared or []
    prologue = set()
    if not native:
        # The source prologue is contiguous: entry NOP/XOR, frame, optional
        # tail-counter bookkeeping, then BPF callee-register saves.
        for function in code.get('functions', []):
            for row in (r for r in rows if r['offset'] >= function['offset']):
                text = re.sub(r'\s+', ' ', row['text'])
                accepted = (text.startswith('nop ') or text == 'xor rax,rax' or
                    text in ('push rbp', 'mov rbp,rsp', 'mov rax,rsp', 'push rax',
                             'push rbx', 'push r12', 'push r13', 'push r14', 'push r15') or
                    text.startswith(('sub rsp,', 'cmp rax,0x21')) or
                    (text.startswith(('ja ', 'jmp ')) and row['offset'] - function['offset'] < 40))
                if not accepted:
                    break
                prologue.add(row['offset'])
    counts = collections.Counter()
    labelled = []
    for row_index, row in enumerate(rows):
        start, end = row['offset'], row['offset'] + row['bytes']
        text = re.sub(r'\s+', ' ', row['text'])
        local = next((s for s in shared if s['start'] <= start and end <= s['end']), None)
        helper = next((s for s in ranges if s['start'] <= start and end <= s['end']), None)
        if local:
            category = 'local_subprograms'
        elif helper:
            category = 'identified_inline_helpers'
        elif text.startswith('nop'):
            category = 'nop_reserved'
        elif (native and (start < body[0] or start >= body[1])) or start in prologue:
            category = 'frame_control'
        elif (text.startswith(('push ', 'pop ', 'sub rsp,', 'add rsp,', 'ret', 'leave')) or
              text in ('mov rbp,rsp', 'mov rsp,rbp')):
            category = 'frame_control'
        elif row_index > 0 and rows[row_index - 1]['text'] == 'leave' and text.startswith('jmp '):
            category = 'frame_control'
        elif re.search(r'\[(?:r[bs]p)(?:[+\-\]])', text):
            category = 'stack_relative_ops'
        else:
            category = 'remaining_body'
        counts[category] += row['bytes']
        labelled.append(dict(**row, category=category))
    total = (ROOT / code['path']).stat().st_size
    assert sum(counts.values()) == total
    return dict(total=total, parts=dict(counts), inline_regions=ranges,
                shared_regions=shared, labelled_instructions=labelled)


def main():
    os.sched_setaffinity(0, {16, 18})
    stage = sys.argv[1]
    folder = HERE / stage
    folder.mkdir(exist_ok=False)
    inventory = json.loads((HERE / 'inventory.json').read_text())
    decoded = json.loads((HERE / 'decoded.json').read_text())
    programs = []
    for program in decoded['programs']:
        if 'native_code' not in program:
            continue
        candidates = [(match, cache) for match in program['cache_matches']
                      for cache in inventory['cache_inventory']
                      if cache['run'] == program['run'] and cache['cache_key'] == match['cache_key']
                      and cache['name_candidate'] and len(match['offsets']) == 1]
        assert len(candidates) == 1
        match, cache = candidates[0]
        plan_path = next(x['output'] for x in cache['retained'] if x['output'].endswith('link-plan.json'))
        plan = json.loads((ROOT / plan_path).read_text())
        start, length = match['offsets'][0], match['blob_bytes']
        body = start, start + length
        program['native_code'].update(payload_start=start, native_relocations=match['relocations'])
        frozen = [p for p in cache['proofs'] if p['member'].endswith('blob.frozen.proof.o')]
        assert len(frozen) == 1
        assert next(s['bytes'] for s in frozen[0]['sections'] if s['name'] == '.native_link_rodata') == 0
        locals_ = [f for f in frozen[0]['functions'] if f['address'] > 0]
        targets = sorted({int(m[1], 16) for i in program['native_code']['instructions']
                          if (m := re.match(r'call\s+0x([0-9a-f]+)$', i['text']))
                          and body[0] <= int(m[1], 16) < body[1]})
        assert len(targets) == len(locals_)
        shared = []
        for index, function in enumerate(sorted(locals_, key=lambda f: f['address'])):
            end = targets[index + 1] if index + 1 < len(targets) else body[1]
            assert end - targets[index] == function['bytes']
            shared.append(dict(start=targets[index], end=end, name=function['name']))
        original_shared = [dict(start=f['offset'], end=f['offset'] + f['bytes'],
                                name='JIT subprogram (source name not retained)')
                           for f in program['original_code']['functions'][1:]]
        programs.append(dict(app=program['app'], image='4ac11a36f634', cache_key=cache['cache_key'],
            program=cache['entries'][0], native=account(program['native_code'], plan, True, body, shared),
            jit=account(program['original_code'], plan, False, shared=original_shared),
            metadata_and_pools=dict(elf_core_abi_metadata_copied=0,
                separate_readonly_pool_bytes=0,
                evidence='Selected frozen proof native_link_rodata is empty; ABI/IR/ELF metadata are not appended by the kernel linker. Address immediates remain instruction bytes.')))
    # Tetragon is a separately labelled later-image observation, not a repair
    # of the missing instruction snapshot on4ac.
    donor = ROOT / 'kprog/results/x86-run28-29-regressions-20261129/live-tracepoint-518'
    cache = donor / 'cache/831d2695ac92/7a88a1c55248ad2d'
    plan = json.loads(next(cache.glob('*.link-plan.json')).read_text())
    native = decode(donor / 'progs/prog-706-generic_tracepo.jited.bin', folder, 'tetragon-native')
    jit = decode(donor / 'progs/prog-705-generic_tracepo.jited.bin', folder, 'tetragon-jit')
    jit['functions'] = [dict(offset=0, bytes=14942)]
    blob = (cache / '7a88a1c55248ad2d.blob.bin').read_bytes()
    assert len(blob) == 13597 and (ROOT / native['path']).stat().st_size == 13643
    donor_cache = dict(cache_key='7a88a1c55248ad2d', retained=[dict(output=str(p.relative_to(ROOT)))
                       for p in cache.iterdir() if p.is_file()])
    bound = masked_matches(donor_cache, (ROOT / native['path']).read_bytes())
    assert len(bound['offsets']) == 1
    body_start = bound['offsets'][0]
    native.update(payload_start=body_start, native_relocations=bound['relocations'])
    with next(cache.glob('*.blob.frozen.proof.o')).open('rb') as stream:
        elf = ELFFile(stream)
        assert elf.get_section_by_name('.native_link_rodata')['sh_size'] == 0
    programs.append(dict(app='tetragon/observer', program='generic_tracepoint_event', image='518695727325',
        scope='Separate retained518capture;4achot dump absent. Same reported length does not prove byte identity.',
        native=account(native, plan, True, (body_start, body_start + len(blob))), jit=account(jit, plan, False),
        metadata_and_pools=dict(elf_core_abi_metadata_copied=0, separate_readonly_pool_bytes=0)))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        programs=programs, arm=inventory['arm'],
        definitions=['Categories are disjoint and reconcile to installed bytes.',
            'Identified inline helpers are a source-pattern lower bound; unrecognized inline code remains in remaining_body.',
            'Stack-relative operations include real keys/locals as well as spills; they are not all avoidable overhead.',
            'Inline tail-call regions include their cleanup; local subprograms include their own frame/stack operations.',
            'NOP/reserved bytes may be patch slots or alignment; no claim they can be deleted.',
            'Dead-code absence is not established by this physical accounting.',
            'ARM installed part observations are unavailable, never zero; static P is not substituted.'])
    with (HERE / (stage + '.json')).open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    columns = ['frame_control', 'stack_relative_ops', 'identified_inline_helpers', 'local_subprograms', 'nop_reserved', 'remaining_body']
    lines = ['# Measured x86 code parts', '',
        'Bytes per installed program; identified inline helpers are a lower bound. See JSON for ranges and definitions.', '',
        '| App / capture | Side | Total | Frame/control | Stack ops | Inline identified | Local subprograms | NOP/reserved | Remaining |',
        '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for p in programs:
        for side in ('native', 'jit'):
            row = p[side]
            lines.append('| ' + ' | '.join([p['app'] + ' / ' + p['image'], side, str(row['total']),
                *[str(row['parts'].get(c, 0)) for c in columns]]) + ' |')
    lines += ['', 'ARM installed-code part counts: unobserved for all six apps in the retained captures. See inventory.json for hot identities and paired lengths.', '']
    with (HERE / (stage + '.md')).open('x') as stream:
        stream.write('\n'.join(lines))
    print('\n'.join(lines), flush=True)


if __name__ == '__main__':
    main()
