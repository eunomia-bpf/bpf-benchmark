"""Resolve actual installed native/JIT calls and validate captured cache bindings."""
from collections import Counter
from pathlib import Path
import bisect
import datetime
import json
import os
import re
import struct
import subprocess

HERE = Path(__file__).resolve().parent
CAPTURE = HERE / 'map-ops-installed/capture'


def program(ident):
    source, = CAPTURE.glob(f'progs/prog-{ident}-*.jited.bin')
    raw = source.read_bytes()
    functions, offset = [], 0
    for line in source.with_name(source.name.replace('.jited.bin', '.funcs.txt')).read_text().splitlines():
        address, size = line.split()
        functions.append(dict(offset=offset, address=int(address, 16), bytes=int(size)))
        offset += int(size)
    assert offset == len(raw)
    return source, raw, functions


def jit_calls(ident, symbols, output):
    source, raw, functions = program(ident)
    proc = subprocess.run(['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64',
                           '--insn-width=16', str(source)], capture_output=True)
    (output / f'{ident}.dis').write_bytes(proc.stdout)
    (output / f'{ident}.stderr').write_bytes(proc.stderr)
    proc.check_returncode()
    calls = []
    starts = [f['offset'] for f in functions]
    for line in proc.stdout.decode().splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s*((?:[0-9a-f]{2} )+)\s*(\S+)', line)
        if not match:
            continue
        offset, encoded = int(match[1], 16), bytes.fromhex(match[2])
        if encoded[0] != 0xe8:
            continue
        assert len(encoded) == 5
        fn = functions[bisect.bisect_right(starts, offset) - 1]
        address = fn['address'] + offset - fn['offset']
        target = address + 5 + struct.unpack_from('<i', encoded, 1)[0]
        internal = any(f['address'] <= target < f['address'] + f['bytes'] for f in functions)
        calls.append(dict(offset=offset, address=hex(address), target=hex(target),
                          symbol=symbols.get(target), internal=internal))
    return dict(id=ident, source=str(source), bytes=len(raw), functions=functions, calls=calls,
                external_call_sites=dict(Counter(c['symbol'] or c['target'] for c in calls if not c['internal'])))


def native_matches(ident, symbols):
    source, installed, functions = program(ident)
    assert len(functions) == 1
    address = functions[0]['address']
    matches = []
    for blob in sorted(CAPTURE.glob('cache/*/*.blob.bin')):
        raw = blob.read_bytes()
        start = installed.find(raw[:14])
        if start < 0 or start + len(raw) > len(installed):
            continue
        key = blob.name.split('.')[0]
        plans = list(blob.parent.glob(key + '.*link-plan.json'))
        for path in plans:
            plan = json.loads(path.read_text())
            helpers = {h['name']: h['addr'] for h in plan['helpers']}
            if helpers['__native_prog_type'] != 5:
                continue
            expected, calls, patches = bytearray(raw), [], []
            for offset, kind, target in struct.iter_unpack('<IIQ', blob.with_name(key + '.relocs.bin').read_bytes()):
                assert kind == 1
                if raw[offset] != 0xe8 or installed[start + offset] != 0xe8:
                    break
                actual = address + start + offset + 5 + struct.unpack_from('<i', installed, start + offset + 1)[0]
                calls.append(dict(offset=offset, target=hex(target), actual=hex(actual),
                                  symbol=symbols.get(actual), target_matches=(actual == target)))
                struct.pack_into('<i', expected, offset + 1, target - (address + start + offset + 5))
            else:
                for line in blob.with_name(key + '.map-patches.tsv').read_text().splitlines():
                    name, offset = line.split('\t')
                    offset = int(offset)
                    pointer = struct.unpack_from('<Q', installed, start + offset)[0]
                    expected[offset:offset + 8] = installed[start + offset:start + offset + 8]
                    patches.append(dict(name=name, offset=offset, pointer=hex(pointer)))
                if expected != installed[start:start + len(raw)]:
                    continue
                matches.append(dict(key=key, blob=str(blob), plan=str(path), body_offset=start,
                    body_bytes=len(raw), all_other_body_bytes_equal=True,
                    calls=calls, all_call_targets_equal=all(c['target_matches'] for c in calls),
                    call_sites=dict(Counter(c['symbol'] or c['actual'] for c in calls)),
                    map_patches=patches,
                    map_specific_helpers={name: hex(value) for name, value in helpers.items()
                                          if name.startswith(('bpf_map_update_elem@', 'bpf_map_delete_elem@'))}))
    return dict(id=ident, source=str(source), bytes=len(installed), functions=functions, matches=matches)


def main():
    os.sched_setaffinity(0, {16, 18})
    output = HERE / 'map-ops-installed-disassembly'
    output.mkdir(exist_ok=False)
    controller = json.loads((HERE / 'map-ops-installed/controller.json').read_text())
    assert controller['status'] == 'complete'
    symbols = {int(w[0], 16): w[2] for line in (CAPTURE / 'kallsyms.txt').read_text().splitlines()
               if len(w := line.split()) >= 3}
    rows = []
    for label, generic, direct, count in [('root', 'bpf_map_update_elem', 'htab_lru_percpu_map_update_elem', 40),
                                          ('arg', 'bpf_map_delete_elem', 'htab_map_delete_elem', 1)]:
        load = controller['loads'][label]
        original = jit_calls(int(load['original']['fields']['id']), symbols, output)
        native = native_matches(int(load['native']['fields']['id']), symbols)
        assert native['functions'][0]['address'] == int(load['native']['fields']['ksym0'], 16)
        assert native['bytes'] == int(load['native']['fields']['jited_len'])
        checks = dict(captured_cache_matches=bool(native['matches']),
            jit_direct_sites=(original['external_call_sites'].get(direct, 0) == count),
            native_direct_sites=bool(native['matches']) and all(m['call_sites'].get(direct, 0) == count
                and m['call_sites'].get(generic, 0) == 0 and m['all_call_targets_equal'] for m in native['matches']))
        rows.append(dict(label=label, load=load, original_jit=original, native=native, checks=checks))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), rows=rows,
        image='2f22f89c858a5c67a72be81fae0d52be6bfe7f7faf861a3f3035d672e449fa77',
        all_checks_passed=all(all(r['checks'].values()) for r in rows),
        limits=['Install-triggered functional capture, not one of the original timing runs.',
                'All matching cache candidates retained; map labels/operands do not prove timed map contents or perCPU placement.',
                'Static sites are not dynamic invocation counts; no measured speedup or run-variation cause claimed.'])
    with (HERE / 'map-ops-installed-review.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    for row in rows:
        print(row['label'], row['checks'], 'jit_bytes', row['original_jit']['bytes'],
              'native_bytes', row['native']['bytes'],
              'native_candidates', [(m['key'], m['call_sites']) for m in row['native']['matches']])
    if not report['all_checks_passed']:
        raise RuntimeError('Installed direct-map-call verification failed; raw report retained')


if __name__ == '__main__':
    main()
