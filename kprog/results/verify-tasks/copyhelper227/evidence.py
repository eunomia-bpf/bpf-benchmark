import collections
import gzip
import hashlib
import json
import re
import shutil
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile

raw = Path('/workspaces/kprog-raw/copyhelper227')
prior = Path('/workspaces/kprog-raw/copyhelper226')
key = 'x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
obj = prior / 'gen-v2' / key / 'trusted_x86.bpf.o'
log = prior / 'loads/loads-post-fg2gAp' / (key + '.log.gz')
lines = gzip.open(log, 'rt', errors='replace').read().splitlines()
visits = collections.Counter()
for line in lines:
    match = re.match(r'(\d+): \([0-9a-f]{2}\)', line)
    if match:
        visits[int(match[1])] += 1
failure = next(i for i, line in enumerate(lines) if 'R1 min value is negative' in line)
with obj.open('rb') as handle:
    elf = ELFFile(handle)
    btf = elf.get_section_by_name('.BTF').data()
    ext = elf.get_section_by_name('.BTF.ext').data()
    hdr = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[hdr[3] + hdr[6]:hdr[3] + hdr[6] + hdr[7]]

    def string(offset):
        return strings[offset:strings.index(b'\0', offset)].decode(errors='replace')

    hdr = struct.unpack_from('<HBBIIIII', ext)
    at = hdr[3] + hdr[6]
    end = at + hdr[7]
    size = struct.unpack_from('<I', ext, at)[0]
    at += 4
    records = []
    while at < end:
        section, number = struct.unpack_from('<II', ext, at)
        at += 8
        for _ in range(number):
            offset, file, source, location = struct.unpack_from('<IIII', ext, at)
            at += size
            if string(section) == 'kprobe/trusted':
                records.append(dict(B=offset // 8, file=string(file),
                                    C_line=location >> 10, source_line=string(source)))
    code = elf.get_section_by_name('kprobe/trusted').data()
    heads = set()
    for offset in range(0, len(code), 8):
        opcode, regs, branch, immediate = struct.unpack_from('<BBhi', code, offset)
        if opcode & 7 in (5, 6) and opcode & 0xf0 not in (0x80, 0x90) and branch < 0:
            heads.add(offset // 8 + 1 + branch)
    printed_heads = sorted(((head, visits[head]) for head in heads if visits[head]),
                           key=lambda pair: (-pair[1], pair[0]))
    head_evidence = []
    for head, count in printed_heads[:12]:
        before = [record for record in records if record['B'] <= head]
        head_evidence.append(dict(B=head, printed_occurrences=count,
                                  location=before[-1] if before else None))

evidence = dict(
    candidate='ad4842d55f41f66f04d36380806336b9316dd699',
    object=str(obj), object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
    log=str(log), log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
    verdict='refused', first_refusal_B=11633, native_P='0x1138',
    native_instruction='mov rcx,QWORD PTR [r15+rcx*1]', processed=153721,
    checker_frames=[496, 0], rounded_call_chain_bytes=512,
    object_frame_scan={'kprobe/trusted': 488, '.text': 0},
    refusal_context=lines[max(0, failure - 13):failure + 5],
    source_mapping=[record for record in records if 11594 <= record['B'] <= 11638],
    printed_backward_heads=head_evidence,
    printed_instruction_records=sum(visits.values()),
    printed_log_lines=len(lines),
    visit_scope='Printed standard load log only; no full-state capture was made for this B.',
    prior=dict(candidate='c97390d3c7', first_refusal_B=108665, processed=16777217,
               heads=[dict(B=107951, P='0x1375', visits=1702),
                      dict(B=103426, P='0x1340..0x1355', visits=1277),
                      dict(B=107948, P='0x136b/0x136f', visits=1276)]),
    cause='The captured source base has an inferred offset interval [-4096,4095]. '
          'The independently bounded displacement [0,4095] yields [-4096,8190] '
          'at the qword read. The first refusal precedes the previously captured P0x1375 loop.',
)
(raw / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
files = ['generation-v2.exit', 'pipeline-v2.exit', 'pipeline.log']
for name in files:
    shutil.copyfile(prior / name, raw / ('predecessor-' + name))
for pattern in ['*.bsame.txt', '*.frames.json', '*.context.json', '*.claim.txt',
                '*.add.txt', 'load-decisions-*.json', 'loads-*.results.json', 'verify-source.txt']:
    for source in (prior / 'loads').glob(pattern):
        shutil.copyfile(source, raw / ('predecessor-' + source.name))
for directory in (prior / 'gen-v2').iterdir():
    if directory.is_dir() and (directory / 'gen.json').exists():
        shutil.copyfile(directory / 'gen.json', raw / (directory.name + '.gen.json'))
print(json.dumps(dict(first_refusal_B=11633, native_P='0x1138', processed=153721,
                      printed_backward_heads=[(x['B'],x['printed_occurrences']) for x in head_evidence[:4]])))
