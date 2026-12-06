import gzip
import hashlib
import json
import pathlib
import struct
import subprocess

from elftools.elf.elffile import ELFFile

ROOT = pathlib.Path('/workspaces/kprog-raw/atetframe98')
PREVIOUS = pathlib.Path('/workspaces/kprog-raw/atetframe96')
REQUEST = 'arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
DIRECTORY = PREVIOUS / 'gen' / REQUEST
OBJ = DIRECTORY / 'trusted_arm64.bpf.o'
PROOF = DIRECTORY / 'trusted_arm64.proof.o'
LOG = PREVIOUS / 'results' / 'atetframe96-001' / (REQUEST + '.log.gz')

with OBJ.open('rb') as stream:
    elf = ELFFile(stream)
    btf = elf.get_section_by_name('.BTF').data()
    header = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[header[3] + header[6]:header[3] + header[6] + header[7]]

    def name(offset):
        return strings[offset:strings.index(b'\0', offset)].decode(errors='replace')

    ext = elf.get_section_by_name('.BTF.ext').data()
    header = struct.unpack_from('<HBBIIIIIII', ext)
    start = header[3] + header[6]
    end = start + header[7]
    record_size = struct.unpack_from('<I', ext, start)[0]
    cursor = start + 4
    rows = []
    while cursor < end:
        section, count = struct.unpack_from('<II', ext, cursor)
        cursor += 8
        for _ in range(count):
            offset, filename, line, location = struct.unpack_from('<IIII', ext, cursor)
            cursor += record_size
            if name(section) == 'kprobe/trusted':
                rows.append(dict(B=offset // 8, file=name(filename),
                                 line=location >> 10, column=location & 1023,
                                 text=name(line)))
    rows.sort(key=lambda row: row['B'])
    location = [row for row in rows if row['B'] <= 350][-1]
    following = next(row for row in rows if row['B'] > 350)
    bytecode = elf.get_section_by_name('kprobe/trusted').data()
    decoded = []
    for index in range(345, 354):
        opcode, registers, offset, immediate = struct.unpack_from('<BBhi', bytecode, index * 8)
        decoded.append(dict(B=index, opcode=hex(opcode), dst=registers & 15,
                            src=registers >> 4, offset=offset, immediate=immediate))

disassembly = subprocess.run(
    ['llvm-objdump-18', '-d', '--no-show-raw-insn', str(PROOF)],
    check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.splitlines()
hits = [index for index, text in enumerate(disassembly)
        if 'ldur\tw23, [x22, #0x3f]' in text]
assert len(hits) == 1, hits
hit = hits[0]
assert disassembly[hit].lstrip().startswith('4c:')
assert location['B'] == 348 and following['B'] == 351
assert 'ARM64_X23, ARM64_X22' in location['text'] and '63ULL' in location['text']
assert decoded[5] == dict(B=350, opcode='0x7b', dst=10, src=0, offset=-536, immediate=0)

with gzip.open(LOG, 'rt') as stream:
    log_lines = stream.read().splitlines()
refusal = next(index for index, text in enumerate(log_lines) if 'invalid write to stack' in text)
evidence = dict(
    request=REQUEST, source_commit='fdadfcf6a6172cb7112eca57a3037a17e9853381',
    verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10',
    object=str(OBJ), object_sha256=hashlib.sha256(OBJ.read_bytes()).hexdigest(),
    proof=str(PROOF), proof_sha256=hashlib.sha256(PROOF.read_bytes()).hexdigest(),
    log=str(LOG), log_sha256=hashlib.sha256(LOG.read_bytes()).hexdigest(),
    verdict='refused', processed=589, B=350,
    instruction='*(u64 *)(r10 -536) = r0',
    source_location=location, next_source_location=following,
    source_location_range_B=[348, 350],
    P='0x4c', native_function='generic_kprobe_filter_arg',
    native_instruction='ldur w23, [x22, #0x3f]',
    mapping_scope='BTF location associates B350 with the lowering of P0x4c; B350 is a compiler spill.',
    native_instruction_matches=len(hits),
    native_disassembly=disassembly[max(0, hit - 4):hit + 5],
    B_decoded=decoded, checker_excerpt=log_lines[max(0, refusal - 4):refusal + 5],
    next_step='Measure entry-function stack-slot ownership and live ranges around the P0x4c lowering, then reduce the spill frame while preserving typed provenance and grouped release semantics. Compare a changed B against this retained candidate before an eligible first load.')
(ROOT / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
print('B350: stack spill r0 at -536; source range B348..B350; native P0x4c; processed 589.')
