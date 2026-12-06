from pathlib import Path
import hashlib
import json
import struct
import subprocess
from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/arange96')
PREV = Path('/workspaces/kprog-raw/arange95')
REPO = Path('/workspaces/repository')
TOOLS = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
SOURCE = '44acc5696bd21b681327a10145b2588813623409'


def command(args):
    return subprocess.run(args, cwd=REPO, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, check=True).stdout


source = command(['git', 'show', SOURCE + ':kprog/verifier_shaping.py'])
assert "0xbfc: (2, 'ARM64_X10', 'ARM64_X8')" in source
assert "(2, 0xbf8, 0xbfc, 0xc00)" in source
assert "0xbfc: ('strh', ('w8', '[x0, w10, uxtw]'))" in source
contract = dict(source_commit=SOURCE, file='kprog/verifier_shaping.py',
                store_P='0xbfc', width_bits=16, index='ARM64_X10', value='ARM64_X8',
                tail_load_P='0xbf8', advance_P='0xc00',
                matching_source_lines=[dict(line=i + 1, source=line)
                                       for i, line in enumerate(source.splitlines())
                                       if '0xbfc' in line and 5500 < i < 5700])
(RAW / 'source-contract.json').write_text(json.dumps(contract, indent=2) + '\n')

records = json.loads((PREV / 'final-records.json').read_text())
completion = json.loads((PREV / 'completion.json').read_text())
assert completion['done'] and not completion['landed']
assert completion['action'] == 'drop' and completion['action_rc'] == 0
evidence = []
for record in records:
    request = record['request']
    directory = PREV / 'gen' / request
    obj = directory / 'trusted_arm64.bpf.o'
    context = Path(record['context'])
    indexed = json.loads(command(['python3', str(TOOLS / 'vindex.py'),
                                  'lookup', str(obj), str(context)]))
    assert indexed['verdict'] == record['verdict'] == 'refused'
    assert indexed['task'] == 'arange95'
    summary = command(['python3', str(TOOLS / 'vlog.py'), record['log']]).strip()
    assert '\tB152602\t' in summary and 'processed=16777217' in summary
    with obj.open('rb') as stream:
        elf = ELFFile(stream)
        btf = elf.get_section_by_name('.BTF').data()
        header = struct.unpack_from('<HBBIIIII', btf)
        strings = btf[header[3] + header[6]:header[3] + header[6] + header[7]]

        def string(offset):
            return strings[offset:strings.index(b'\0', offset)].decode()

        ext = elf.get_section_by_name('.BTF.ext').data()
        header = struct.unpack_from('<HBBIIIIIII', ext)
        position = header[3] + header[6]
        end = position + header[7]
        size = struct.unpack_from('<I', ext, position)[0]
        position += 4
        lines = []
        while position < end:
            name, count = struct.unpack_from('<II', ext, position)
            position += 8
            for _ in range(count):
                insn, filename, text, location = struct.unpack_from('<IIII', ext, position)
                position += size
                if string(name) == 'kprobe/trusted':
                    lines.append(dict(B=insn // 8, file=string(filename),
                                      line=location >> 10, source=string(text)))
        nearest = [row for row in lines if row['B'] <= 152602][-1]
        following = next(row for row in lines
                         if row['B'] > 152602 and row['line'] != 0)
        assert nearest['B'] == 152595 and nearest['line'] == 8816
        assert following['B'] == 152612 and 'ARM64_WIDTH_16' in following['source']
        executable = elf.get_section_by_name('kprobe/trusted').data()
        insn = struct.unpack_from('<BBhi', executable, 152602 * 8)
        assert insn == (0x56, 4, 1, 0)
        instructions = [dict(B=i, code=c, dst=r & 15, src=r >> 4, offset=o, immediate=k)
                        for i in range(152595, 152613)
                        for c, r, o, k in [struct.unpack_from('<BBhi', executable, i * 8)]]
    proof = directory / 'trusted_arm64.proof.o'
    with proof.open('rb') as stream:
        native = ELFFile(stream).get_section_by_name('.text').data()
        native_word = struct.unpack_from('<I', native, 0xbfc)[0]
        assert native_word == 0x782a4808
    disassembly = command(['llvm-objdump-18', '-d', '--start-address=0xbf8',
                           '--stop-address=0xc04', str(proof)])
    assert 'strh' in disassembly and 'w8, [x0, w10, uxtw]' in disassembly
    evidence.append(dict(request=request, source_commit=SOURCE,
                         verify_source_commit='c65d03ba6587a59916d4e33853e8757c12664b10',
                         object=str(obj), object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
                         context=str(context), verdict='refused', index_key=indexed['key'],
                         log=record['log'], summary=summary,
                         comparison=record['comparison'], processed=16777217,
                         first_refusal_B=152602, nearest_source=nearest,
                         following_source=following, instructions=instructions,
                         P='0xbfc', native_instruction='strh w8, [x0, w10, uxtw]',
                         native_word=hex(native_word), proof_disassembly=disassembly,
                         interpretation='Processing limit reached in the saved-base tag classification for the 16-bit copy-tail store. This location alone does not identify the incoming state multiplicity.'))
(RAW / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
(RAW / 'completion.json').write_text(json.dumps(completion, indent=2) + '\n')
for row in evidence:
    print(row['request'].rsplit('-', 1)[-1], row['verdict'],
          'processed=' + str(row['processed']), 'B152602', 'P0xbfc', 'indexed=retained')
