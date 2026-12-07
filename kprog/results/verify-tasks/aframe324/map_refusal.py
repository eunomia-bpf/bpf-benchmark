from pathlib import Path
import json, re, struct
from bisect import bisect_right
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/aframe324')
row = (R / 'requests.tsv').read_text().strip().split('\t')
key = row[0] + '-' + row[2]
summary = (R / 'vlog.txt').read_text()
match = re.search(r'\tB(\d+)\t', summary)
report = dict(previous=dict(commit='44205744ae', instruction=21960,
                           native_offset='0xcb0', processed=5057))
processed = re.search(r'processed=(\d+)', summary)
report['previous_candidate'] = dict(commit='ba172398b5',instruction=98937,native_offset='0x1430',processed=9229)
report['earlier'] = dict(commit='7049ffee62',instruction=144708,native_offset='0x5d40',processed=5120)
report['processed'] = int(processed[1]) if processed else None
if match:
    instruction = int(match[1]); report['instruction'] = instruction
    with (R / 'generated' / key / 'trusted_arm64.bpf.o').open('rb') as f:
        elf = ELFFile(f); data = elf.get_section_by_name('.BTF').data()
        entry_count = elf.get_section_by_name('kprobe/trusted')['sh_size'] // 8
        section_name = 'kprobe/trusted' if instruction < entry_count else '.text'
        section_instruction = instruction if instruction < entry_count else instruction - entry_count
        report['section'] = section_name
        report['section_instruction'] = section_instruction
        _, _, _, h, _, _, off, length = struct.unpack_from('<HBBIIIII', data)
        strings = data[h + off:h + off + length]
        def string(i):
            return strings[i:strings.index(b'\0', i)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<I', ext, 4)[0]
        off, length = struct.unpack_from('<II', ext, 16)
        pos, end = h + off, h + off + length
        size = struct.unpack_from('<I', ext, pos)[0]; pos += 4
        while pos < end:
            section, count = struct.unpack_from('<II', ext, pos); pos += 8
            rows = []
            for _ in range(count):
                at, file, src, lc = struct.unpack_from('<IIII', ext, pos); pos += size
                rows.append(dict(offset=at, file=string(file), source=string(src), line=lc >> 10))
            if string(section) == section_name:
                index = bisect_right([x['offset'] for x in rows], section_instruction * 8) - 1
                if index >= 0:
                    loc = rows[index]; report['source_location'] = loc
                    source = Path('/var/tmp/kprog-tmp/aframe324/generated-source.bpf.c')
                    if source.exists():
                        lines = source.read_text().splitlines()[:loc['line']]
                        labels = [re.search(r'arm64_l_([0-9a-f]+):', s) for s in lines]
                        labels = [m[1] for m in labels if m]
                        report['native_offset'] = '0x' + labels[-1] if labels else None
(R / 'refusal-mapping.json').write_text(json.dumps(report, indent=2) + '\n')
print('refusal', report.get('instruction'), 'processed', report.get('processed'),
      'native offset', report.get('native_offset'))
