"""Map a recorded refusal to retained compiler blocks and source labels."""
from pathlib import Path
from io import BytesIO
import gzip, json, re, struct
from elftools.elf.elffile import ELFFile

r = Path('/workspaces/kprog-raw/xlsframe59')
out = Path('/workspaces/kprog-raw/xlsframe60')
summary = json.loads((r / 'verdict-summary.json').read_text())
target = summary['first_refusal_instruction']
if target is None:
    raise SystemExit('No recorded refusal instruction')
with (r / 'direct-byte.bpf.o').open('rb') as f:
    elf = ELFFile(f)
    data = elf.get_section_by_name('kprobe/trusted').data()
    dwarf_lines = []
    dwarf = elf.get_dwarf_info()
    for cu in dwarf.iter_CUs():
        program = dwarf.line_program_for_CU(cu)
        if program is None:
            continue
        previous = None
        for entry in program.get_entries():
            state = entry.state
            if state is None:
                continue
            if previous is not None and previous.address <= target * 8 < state.address:
                dwarf_lines.append(dict(address=previous.address, line=previous.line,
                                        column=previous.column, file=previous.file))
            previous = None if state.end_sequence else state
    entry_section = elf.get_section_index('kprobe/trusted')
    maps = [s for s in elf.iter_sections()
            if s.name == '.llvm_bb_addr_map' and s['sh_link'] == entry_section]
    assert len(maps) == 1
    stream = BytesIO(maps[0].data())
    stream.read(10)
    def uleb():
        value = shift = 0
        while True:
            byte = stream.read(1)[0]
            value |= (byte & 127) << shift
            shift += 7
            if byte < 128:
                return value
    count = uleb()
    offset = 0
    entries = []
    for _ in range(count):
        block, delta, size, meta = [uleb() for _ in range(4)]
        offset += delta
        if offset <= target * 8 < offset + size:
            entries.append(dict(block=block, start_instruction=offset // 8,
                                size_instructions=size // 8))
        offset += size
assert len(entries) == 1, entries
block = entries[0]['block']
mir = Path('/var/tmp/kprog-tmp/xlsframe59/direct-byte.mir')
blocks = {}
metadata = {}
active = None
with mir.open() as f:
    for line in f:
        m = re.match(r'\s*!(\d+) = (.*)', line)
        if m:
            metadata[int(m[1])] = m[2]
        m = re.match(r'  bb\.(\d+)', line)
        if m:
            active = int(m[1])
        if active is not None and block - 3 <= active <= block + 2:
            blocks.setdefault(active, []).append(line.rstrip())
text = '\n'.join('\n'.join(v) for v in blocks.values())
ids = set(map(int, re.findall(r'(?:debug-location |DBG_LABEL )!(\d+)', text)))
locations = {i: metadata[i] for i in sorted(ids) if i in metadata}
native_labels = []
for value in locations.values():
    m = re.search(r'name: "x86_l_([0-9a-f]+)"', value)
    if m:
        native_labels.append('0x' + m[1])
source_label_mapping = []
for row in dwarf_lines:
    candidates = []
    for key, value in metadata.items():
        m = re.search(r'!DILabel\(.*name: "x86_l_([0-9a-f]+)".*line: (\d+)', value)
        if m and int(m[2]) <= row['line']:
            candidates.append((int(m[2]), m[1], key))
    if candidates:
        line, label, key = max(candidates)
        source_label_mapping.append(dict(source_line=row['line'], native_pc='0x'+label,
                                         label_source_line=line, metadata=key))
log = r / 'verdicts' / 'x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz'
excerpts = []
with gzip.open(log, 'rt', errors='replace') as f:
    for line in f:
        m = re.match(r'(\d+):', line)
        if m and target - 8 <= int(m[1]) <= target:
            excerpts.append(line.rstrip())
evidence = dict(request='post-LSEu4v', instruction=target, mapping=entries,
                instruction_fields={i: list(struct.unpack('<BBhi', data[i*8:i*8+8]))
                                    for i in range(target - 8, target + 1)},
                mir_blocks=blocks, source_locations=locations,
                nearby_native_labels=native_labels, dwarf_lines=dwarf_lines,
                source_label_mapping=source_label_mapping, log_excerpts=excerpts)
(out / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
print('B%d -> MIR bb.%d; nearby P labels %s' % (target, block, ', '.join(native_labels)))
