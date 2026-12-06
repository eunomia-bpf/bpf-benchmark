from pathlib import Path
import bisect, collections, gzip, hashlib, json, re, struct, tarfile
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/atetframe197')
OUT = R / 'diagnostic'
OUT.mkdir(exist_ok=True)
with tarfile.open(R / 'atetframe197-diagnostic-result.tar.gz') as archive:
    for member in archive:
        assert member.isfile() and '/' not in member.name
        with archive.extractfile(member) as src, (OUT / member.name).open('wb') as dst:
            import shutil
            shutil.copyfileobj(src, dst)

B = Path('/workspaces/kprog-raw/atetframe196/candidate-gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
assert hashlib.sha256(B.read_bytes()).hexdigest() == '3d309150c3ee0645b6e34a222a8d109ab93bc84b49844a3b68900e1aee0af928'
with B.open('rb') as source:
    elf = ELFFile(source)
    btf = elf.get_section_by_name('.BTF').data()
    _, _, _, header, _, _, strings_off, strings_len = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[header + strings_off:header + strings_off + strings_len]
    def name(offset):
        return strings[offset:strings.index(b'\0', offset)].decode(errors='replace')
    ext = bytearray(elf.get_section_by_name('.BTF.ext').data())
    symbols = elf.get_section_by_name('.symtab')
    for relocation in elf.get_section_by_name('.rel.BTF.ext').iter_relocations():
        offset = relocation['r_offset']
        value = struct.unpack_from('<I', ext, offset)[0]
        struct.pack_into('<I', ext, offset, value + symbols.get_symbol(relocation['r_info_sym'])['st_value'])
    _, _, _, header, _, _, lines_off, lines_len = struct.unpack_from('<HBBIIIII', ext)
    pos = header + lines_off
    limit = pos + lines_len
    size = struct.unpack_from('<I', ext, pos)[0]
    pos += 4
    mappings = {}
    while pos < limit:
        section, count = struct.unpack_from('<II', ext, pos)
        pos += 8
        for _ in range(count):
            offset, filename, text, linecol = struct.unpack_from('<IIII', ext, pos)
            pos += size
            if name(section) == 'kprobe/trusted':
                mappings[offset // 8] = dict(line=linecol >> 10, source=name(text))
keys = sorted(mappings)
anchors = json.loads(Path('/workspaces/kprog-raw/atetframe196/generated-line-map.json').read_text())['anchors']
anchor_lines = sorted(int(line) for line in anchors)
def location(instruction):
    index = bisect.bisect_right(keys, instruction) - 1
    if index < 0:
        return dict(native_pc='unmapped')
    result = dict(mappings[keys[index]])
    anchor = bisect.bisect_right(anchor_lines, result['line']) - 1
    result['native_pc'] = '0x' + anchors[str(anchor_lines[anchor])] if anchor >= 0 else 'unmapped'
    return result

counts = collections.Counter()
samples = collections.defaultdict(list)
instructions = {}
pattern = re.compile(rb'(?:^|[\n\0])(\d+): \(([a-f0-9]{2})\) ([^\n\0]*)')
carry = b''
read_bytes = 0
with gzip.open(OUT / 'full-state.log.gz', 'rb') as stream:
    while chunk := stream.read(1024 * 1024):
        read_bytes += len(chunk)
        data = carry + chunk
        split = max(data.rfind(b'\n'), data.rfind(b'\0'))
        if split < 0:
            carry = data
            continue
        for match in pattern.finditer(data[:split + 1]):
            n = int(match[1])
            counts[n] += 1
            detail = match[3].decode(errors='replace')
            opcode, _, state = detail.partition(';')
            instructions.setdefault(n, opcode.strip())
            if state and len(samples[n]) < 4 and state.strip() not in samples[n]:
                samples[n].append(state.strip())
        carry = data[split + 1:]
for match in pattern.finditer(carry):
    counts[int(match[1])] += 1

native = collections.Counter()
site_instructions = collections.defaultdict(collections.Counter)
for instruction, count in counts.items():
    pc = location(instruction)['native_pc']
    native[pc] += count
    site_instructions[pc][instruction] = count
report = dict(request='post-JJoagQ', source_commit='914354917c38606ecc52cc1a4c42d21f961f94c8',
              B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(), diagnostic_only=True,
              indexed_verdict_unchanged=True, captured_bytes=read_bytes,
              captured_instruction_visits=sum(counts.values()), distinct_instructions=len(counts),
              coverage='rotating allocated log buffer; not a complete chronological trace',
              top_native=[dict(native_pc=pc, visits=count, fraction=count/sum(counts.values())) for pc, count in native.most_common(16)],
              top_instructions=[dict(B=n, visits=count, instruction=instructions.get(n), samples=samples[n], **location(n)) for n, count in counts.most_common(24)])
report['measured_sites'] = [dict(native_pc=pc, visits=count,
    instruction_range=[min(site_instructions[pc]), max(site_instructions[pc])],
    top=[dict(B=n, visits=visits, instruction=instructions.get(n), samples=samples[n], **location(n))
         for n, visits in site_instructions[pc].most_common(8)]) for pc, count in native.most_common(3)]
(R / 'diagnostic-summary.json').write_text(json.dumps(report, indent=2) + '\n')
with gzip.open(R / 'instruction-counts.json.gz', 'wt') as output:
    json.dump(dict(sorted(counts.items())), output)
print('Captured', read_bytes, 'bytes;', sum(counts.values()), 'instruction visits;', len(counts), 'distinct instructions')
for entry in report['top_native'][:8]:
    print(entry['native_pc'], entry['visits'], '%.2f%%' % (100 * entry['fraction']))
for entry in report['top_instructions'][:4]:
    print('B%d' % entry['B'], entry['visits'], entry['native_pc'], entry['instruction'])
(R / 'analysis.done').write_text('complete\n')
