"""Audit one retained tail target's actual bindings, without inferring timed state."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / 'kprog/results/x86-run28-29-regressions-20261129/live-tracepoint-518'
NEW = HERE / 'late-d295-hot/capture'
KEY = 'b65a50cc17fe42df'
CACHE = NEW / 'cache/713a1e996e16'


def symbols(folder):
    return {int(w[0], 16): w[2] for line in (folder / 'kallsyms.txt').read_text().splitlines()
            if len(w := line.split()) >= 3}


def disassemble(folder, ident, destination, label):
    source, = folder.glob(f'progs/prog-{ident}-*.jited.bin')
    functions = [(int(address, 16), int(size)) for address, size in
                 (line.split() for line in source.with_name(source.name.replace('.jited.bin', '.funcs.txt')).read_text().splitlines())]
    raw = source.read_bytes()
    assert len(raw) == sum(size for address, size in functions)
    command = ['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64', '--insn-width=16', str(source)]
    proc = subprocess.run(command, capture_output=True)
    (destination / f'{label}-{ident}.dis').write_bytes(proc.stdout)
    (destination / f'{label}-{ident}.stderr').write_bytes(proc.stderr)
    proc.check_returncode()
    return dict(source=str(source), sha256=hashlib.sha256(raw).hexdigest(), address=functions[0][0],
                functions=[dict(address=hex(address), bytes=size) for address, size in functions],
                bytes=len(raw), command=command, returncode=proc.returncode), raw


def translated(folder, ident):
    path, = folder.glob(f'progs/prog-{ident}-*.xlated.bin')
    raw = path.read_bytes()
    normalized, maps = bytearray(raw), []
    for offset in range(0, len(raw), 8):
        opcode, regs, displacement, imm = struct.unpack_from('<BBhi', raw, offset)
        if opcode == 0x18 and regs >> 4 in (1, 2):
            maps.append(dict(instruction=offset // 8, pseudo=regs >> 4,
                             map_id=imm & 0xffffffff,
                             second_immediate=struct.unpack_from('<i', raw, offset + 12)[0]))
            normalized[offset + 4:offset + 8] = b'\0' * 4
    return dict(source=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                map_references=maps, map_id_normalized_sha256=hashlib.sha256(normalized).hexdigest())


def main():
    os.sched_setaffinity(0, {16, 18})
    destination = HERE / 'tail-code-disassembly-v3'
    destination.mkdir(exist_ok=False)
    plan_path, = CACHE.glob(KEY + '.*link-plan.json')
    plan = json.loads(plan_path.read_text())
    blob = (CACHE / (KEY + '.blob.bin')).read_bytes()
    patches = [(name, int(off)) for name, off in
               (line.split('\t') for line in (CACHE / (KEY + '.map-patches.tsv')).read_text().splitlines())]
    relocs = list(struct.iter_unpack('<IIQ', (CACHE / (KEY + '.relocs.bin')).read_bytes()))
    rows = []
    for label, folder, native, original in [('518', OLD, 704, 703), ('d295', NEW, 714, 713)]:
        syms = symbols(folder)
        row, installed = disassemble(folder, native, destination, label)
        assert len(row['functions']) == 1
        row['original_jit'], jit = disassemble(folder, original, destination, label)
        row['translated'] = translated(folder, original)
        offset = installed.find(blob[:14])
        assert offset >= 0 and installed.find(blob[:14], offset + 1) == -1
        expected = bytearray(blob)
        calls = []
        for off, kind, target in relocs:
            assert kind == 1 and blob[off] == installed[offset + off] == 0xe8
            actual = row['address'] + offset + off + 5 + struct.unpack_from('<i', installed, offset + off + 1)[0]
            calls.append(dict(offset=off, actual=hex(actual), symbol=syms.get(actual),
                              planned_symbol=symbols(NEW)[target]))
            expected[off + 1:off + 5] = installed[offset + off + 1:offset + off + 5]
        bindings = []
        new_syms = symbols(NEW)
        new_base = next(m['percpu_base_addr'] for m in plan['lookup_maps'] if m['percpu_base_addr'])
        for delta in (0, -16):
            name = new_syms[new_base + delta]
            addresses = [a for a, n in syms.items() if n == name]
            assert len(addresses) == 1
            needle = struct.pack('<I', (new_base + delta) & 0xffffffff)
            sites = [i for i in range(len(blob) - 3) if blob[i:i + 4] == needle]
            replacement = struct.pack('<I', addresses[0] & 0xffffffff)
            for off in sites:
                expected[off:off + 4] = replacement
            bindings.append(dict(symbol=name, address=hex(addresses[0]), offsets=sites))
        maps = []
        for name, off in patches:
            pointer = struct.unpack_from('<Q', installed, offset + off)[0]
            expected[off:off + 8] = installed[offset + off:offset + off + 8]
            maps.append(dict(plan_label=name, offset=off, pointer=hex(pointer),
                             offset64=pointer % 64, offset4096=pointer % 4096,
                             occurrences_in_original_jit=jit.count(struct.pack('<Q', pointer))))
        body = installed[offset:offset + len(blob)]
        suffix = installed[offset + len(blob):]
        assert suffix[-5] == 0xe9
        wrapper_target = row['address'] + len(installed) + struct.unpack_from('<i', suffix, len(suffix) - 4)[0]
        row.update(label=label, native_id=native, original_id=original, body_offset=offset,
                   body_bytes=len(blob), calls=calls, symbol_bindings=bindings, map_operands=maps,
                   prefix_hex=installed[:offset].hex(), suffix_hex=installed[offset + len(blob):].hex(),
                   suffix_before_final_jump_hex=suffix[:-5].hex(),
                   wrapper_final_jump=dict(target=hex(wrapper_target), symbol=syms.get(wrapper_target)),
                   unexplained_byte_offsets=[i for i, (a, b) in enumerate(zip(expected, body)) if a != b],
                   all_calls_match_plan_names=all(c['symbol'] == c['planned_symbol'] for c in calls))
        assert len(body) == len(blob)
        rows.append(row)
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), rows=rows,
        plan=str(plan_path), plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        prefix_equal=rows[0]['prefix_hex'] == rows[1]['prefix_hex'],
        suffix_equal=rows[0]['suffix_hex'] == rows[1]['suffix_hex'],
        suffix_equal_except_named_final_jump=(rows[0]['suffix_before_final_jump_hex'] == rows[1]['suffix_before_final_jump_hex']
            and rows[0]['wrapper_final_jump']['symbol'] is not None
            and rows[0]['wrapper_final_jump']['symbol'] == rows[1]['wrapper_final_jump']['symbol']),
        translated_equal_except_map_ids=rows[0]['translated']['map_id_normalized_sha256'] == rows[1]['translated']['map_id_normalized_sha256'],
        limits=['Only retained functional518 target704 and d295 target714; not timed4ac/d295/repeat state.',
                'Map operands are exposed, not proved equal: new-plan labels alone do not identify old runtime maps.',
                'Only recorded call relocations, named GS symbol operands, and explicit map patch positions rebound.',
                'Map-object pointers and JIT occurrences do not identify perCPU element or physical placement.',
                'No claim of dynamic tail reachability or loop iterations; no production change or guest.'])
    with (HERE / 'tail-code-review-v3.json').open('x') as out:
        out.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('rows', 'limits')}))
    for row in rows:
        print(row['label'], 'native_bytes', row['bytes'], 'calls', len(row['calls']),
              'calls_match_plan', row['all_calls_match_plan_names'],
              'unexplained_bytes', len(row['unexplained_byte_offsets']))


if __name__ == '__main__':
    main()
