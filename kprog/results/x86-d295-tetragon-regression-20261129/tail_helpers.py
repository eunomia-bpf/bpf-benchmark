"""Compare captured native/JIT calls, accounting for each JIT function's address."""
from collections import Counter
from pathlib import Path
import bisect
import datetime
import hashlib
import json
import os
import re
import struct
import subprocess

HERE = Path(__file__).resolve().parent
CAPTURE = HERE / 'late-d295-hot/capture'


def code(ident, symbols, destination):
    source, = CAPTURE.glob(f'progs/prog-{ident}-*.jited.bin')
    raw = source.read_bytes()
    functions, starts, offset = [], [], 0
    for line in source.with_name(source.name.replace('.jited.bin', '.funcs.txt')).read_text().splitlines():
        address, size = line.split()
        starts.append(offset)
        functions.append(dict(offset=offset, address=int(address, 16), bytes=int(size)))
        offset += int(size)
    assert offset == len(raw)
    proc = subprocess.run(['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64',
                           '--insn-width=16', str(source)], capture_output=True)
    (destination / f'{ident}.dis').write_bytes(proc.stdout)
    (destination / f'{ident}.stderr').write_bytes(proc.stderr)
    proc.check_returncode()
    calls, unknown, indirect = [], [], []
    for line in proc.stdout.decode().splitlines():
        m = re.match(r'^\s*([0-9a-f]+):\s*((?:[0-9a-f]{2} )+)\s*(\S+)(?:\s+(.*))?$', line)
        if not m:
            continue
        off = int(m[1], 16)
        encoded = bytes.fromhex(m[2])
        if encoded[0] == 0xe8:
            assert len(encoded) == 5
            fn = functions[bisect.bisect_right(starts, off) - 1]
            assert off + 5 <= fn['offset'] + fn['bytes']
            address = fn['address'] + off - fn['offset']
            target = address + 5 + struct.unpack_from('<i', encoded, 1)[0]
            internal = next((i for i, f in enumerate(functions)
                             if f['address'] <= target < f['address'] + f['bytes']), None)
            row = dict(offset=off, address=hex(address), target=hex(target),
                       symbol=symbols.get(target), internal_function=internal)
            calls.append(row)
            if internal is None and row['symbol'] is None:
                unknown.append(row)
        elif m[3].startswith(('call', 'jmp')) and '*' in (m[4] or ''):
            indirect.append(dict(offset=off, text=m[3] + ' ' + (m[4] or '')))
    xlated = source.with_name(source.name.replace('.jited.bin', '.xlated.bin'))
    bpf = xlated.read_bytes()
    bases = [a for a, n in symbols.items() if n == '__bpf_call_base']
    assert len(bases) == 1
    helpers = []
    for off in range(0, len(bpf), 8):
        opcode, regs, branch, imm = struct.unpack_from('<BBhi', bpf, off)
        if opcode == 0x85 and regs >> 4 == 0:
            helpers.append(dict(instruction=off // 8, immediate=imm,
                symbol=symbols.get(bases[0] + imm), tail_call_helper_id=(imm == 12)))
    return dict(id=ident, source=str(source), sha256=hashlib.sha256(raw).hexdigest(),
        bytes=len(raw), functions=functions, calls=calls, unknown_external_calls=unknown,
        indirect_transfers=indirect,
        external_call_sites=dict(Counter(c['symbol'] or c['target'] for c in calls
                                        if c['internal_function'] is None)),
        xlated=dict(source=str(xlated), sha256=hashlib.sha256(bpf).hexdigest(),
                    bytes=len(bpf), helper_sites=helpers,
                    named_helper_counts=dict(Counter(h['symbol'] for h in helpers if h['symbol']))))


def main():
    os.sched_setaffinity(0, {16, 18})
    destination = HERE / 'tail-helper-disassembly'
    destination.mkdir(exist_ok=False)
    symbols = {int(w[0], 16): w[2] for line in (CAPTURE / 'kallsyms.txt').read_text().splitlines()
               if len(w := line.split()) >= 3}
    rows = []
    for original, native in [(703, 704), (705, 706), (707, 708), (709, 710), (711, 712), (713, 714)]:
        a, b = code(original, symbols, destination), code(native, symbols, destination)
        rows.append(dict(original=a, native=b,
                         original_named_calls_match_xlated=a['external_call_sites'] == a['xlated']['named_helper_counts']))
        print(original, native, 'JIT', json.dumps(a['external_call_sites']),
              'native', json.dumps(b['external_call_sites']))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), cases=rows,
        scope='Retained d295 functional capture only; static call sites, not executed call counts.',
        limits=['Each function has its own runtime base; concatenated dump offsets alone cannot resolve JIT calls.',
                'Inlining, local C routines and loop layout can change static call counts without changing dynamic work.',
                'BPF tail-call helper12 is lowered without a normal helper call.',
                'Unknown addresses and indirect transfers remain explicit; no inference from omitted calls.',
                'No new guest or production change; this does not establish original timing-variation causality.'])
    with (HERE / 'tail-helper-review.json').open('x') as out:
        out.write(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
