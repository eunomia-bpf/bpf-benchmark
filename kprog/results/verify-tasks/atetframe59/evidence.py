from pathlib import Path
import gzip
import hashlib
import importlib.util
import json
import re
import struct

from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/atetframe58')
OUT = Path('/workspaces/kprog-raw/atetframe59')
spec = importlib.util.spec_from_file_location('frame', R / 'frame.py')
frame = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frame)
rows = []
for result in json.loads((R / 'load-results.json').read_text()):
    short = result['key'].split('-')[-1]
    previous = ''
    first = None
    processed = None
    with gzip.open(result['log'], 'rt', errors='replace') as log:
        for line in log:
            if first is None and 'invalid write to stack' in line:
                first = (int(re.match(r'(\d+):', previous)[1]), line.strip())
            m = re.search(r'processed (\d+) insns', line)
            if m:
                processed = int(m[1])
            previous = line
    assert first is not None and processed is not None
    idx, reason = first
    obj = Path(result['B'])
    with obj.open('rb') as f:
        elf = ELFFile(f)
        raw = elf.get_section_by_name('kprobe/trusted').data()
        opcode, registers, offset, immediate = struct.unpack_from('<BBhi', raw, idx * 8)
        assert opcode == 0x7b and registers & 15 == 10
        btf = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', btf)
        strings = btf[h[3] + h[6]:h[3] + h[6] + h[7]]

        def string(pos):
            return strings[pos:strings.find(b'\0', pos)].decode(errors='replace')

        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        cursor = h[3] + h[6]
        end = cursor + h[7]
        record_size = struct.unpack_from('<I', ext, cursor)[0]
        cursor += 4
        mapping = None
        while cursor < end:
            section, count = struct.unpack_from('<II', ext, cursor)
            cursor += 8
            if string(section) == 'kprobe/trusted':
                info = [struct.unpack_from('<IIII', ext, cursor + n * record_size)
                        for n in range(count)]
                source = max(v for v in info if v[0] <= idx * 8)
                mapping = dict(first_instruction=source[0] // 8,
                               file=string(source[1]), line=source[3] >> 10,
                               column=source[3] & 1023,
                               statement=string(source[2]).strip())
            cursor += count * record_size
        assert mapping is not None
    measurement = frame.measure(obj)
    fn = measurement['functions']['trusted_arm64_arm64_sim_xdp']
    indexed = result['index']
    assert indexed['verdict'] == result['status'] == 'refused'
    assert indexed['added'] is True
    rows.append(dict(request=result['key'], application=result['app'],
                     source_commit=result['source_commit'],
                     verify_commit=result['verify_commit'], verdict=result['status'],
                     B=result['B'], B_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
                     B_digest=indexed['B_digest'], index_key=indexed['key'],
                     context_digest=indexed['context_digest'], context=result['context'],
                     log=result['log'], processed=processed, first_refusal_instruction=idx,
                     first_refusal=reason,
                     instruction=dict(opcode=opcode, destination=registers & 15,
                                      source=registers >> 4, offset=offset,
                                      immediate=immediate, width=8),
                     generated_source=mapping, physical_frame_bytes=fn['frame'],
                     rounded_frame_bytes=fn['rounded'],
                     frame_excess_bytes=fn['frame'] - 512,
                     deepest_instructions=fn['deepest'],
                     comparison=(R / (short + '.retained-comparison.txt')).read_text().strip(),
                     new_loads_this_task=0))
(OUT / 'evidence.json').write_text(json.dumps(rows, indent=2) + '\n')
for r in rows:
    print(r['request'].split('-')[-1], r['verdict'],
          'B' + str(r['first_refusal_instruction']),
          'processed=' + str(r['processed']), 'frame=' + str(r['physical_frame_bytes']),
          'C' + str(r['generated_source']['line']))
