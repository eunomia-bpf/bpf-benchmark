from pathlib import Path
import bisect
import gzip
import hashlib
import json
import re
import shutil
import struct
import subprocess

from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/arange118')
PREV = Path('/workspaces/kprog-raw/arange117')
OUT = Path('/workspaces/repository/kprog/results/verify-tasks/arange118')
SOURCE = 'a2d35892f683aa950233d4b6a1c27c6a12e8b985'
NATIVE = json.loads(Path('/workspaces/kprog-raw/arange112/native-source-map.json').read_text())
TOOL = '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'


def source_mapping(obj, instruction):
    with obj.open('rb') as stream:
        elf = ELFFile(stream)
        btf = elf.get_section_by_name('.BTF').data()
        ext = elf.get_section_by_name('.BTF.ext').data()
        header = struct.unpack_from('<HBBIIIII', btf)
        strings = btf[header[3] + header[6]:header[3] + header[6] + header[7]]

        def string(offset):
            return strings[offset:strings.index(b'\0', offset)].decode()

        header = struct.unpack_from('<HBBIIIII', ext)
        pos = header[3] + header[6]
        end = pos + header[7]
        size = struct.unpack_from('<I', ext, pos)[0]
        pos += 4
        sections = {}
        while pos < end:
            name, count = struct.unpack_from('<II', ext, pos)
            pos += 8
            rows = []
            for _ in range(count):
                off, file, line, number = struct.unpack_from('<IIII', ext, pos)
                pos += size
                rows.append(dict(B=off // 8, file=string(file), line=string(line),
                                 line_number=number >> 10))
            sections[string(name)] = rows
        rows = sections['kprobe/trusted']
        index = bisect.bisect_right([row['B'] for row in rows], instruction) - 1
        row = dict(rows[index])
        row.update(endpoint_B=instruction, last_B=rows[index + 1]['B'] - 1,
                   section='kprobe/trusted', native=NATIVE[row['line'].strip()])
        assert row['B'] <= instruction <= row['last_B']
        assert row['native'] == [dict(P='0xc68', mnemonic='ldr', operands=['w8', '[sp, #168]'])]
        return row


records = []
vlogs = []
for phase in ['arange117-001', 'arange117-002']:
    verdicts = json.loads((PREV / (phase + '-verdicts.json')).read_text())
    for verdict in verdicts:
        if 'verdict' not in verdict:
            continue
        request = verdict['request']
        directory = PREV / 'gen' / request
        obj = directory / 'trusted_arm64.bpf.o'
        proof = directory / 'trusted_arm64.proof.o'
        gen = json.loads((directory / 'gen.json').read_text())
        assert gen['source_commit'] == SOURCE and gen['status'] == 'generated'
        context = Path(verdict['context'])
        lookup = subprocess.run(['python3', TOOL, 'lookup', str(obj), str(context)],
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
        indexed = json.loads(lookup.stdout)
        assert indexed['match'] and indexed['verdict'] == 'refused' and indexed['matching_loads'] == 1
        log = Path(verdict['log'])
        with gzip.open(log, 'rt') as stream:
            lines = stream.readlines()
        instruction_rows = [line for line in lines if re.match(r'^\d+: \(', line)]
        endpoint = int(instruction_rows[-1].split(':', 1)[0])
        assert endpoint == 167668
        stats = next(line.strip() for line in lines if line.startswith('processed '))
        assert 'processed 16777217 insns (limit 16777216)' in stats
        mapping = source_mapping(obj, endpoint)
        disasm = subprocess.run(['llvm-objdump-18', '-d', '--start-address=0xc68',
                                 '--stop-address=0xc6c', str(proof)], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, check=True)
        native_line = next(line.strip() for line in disasm.stdout.splitlines() if re.match(r'\s*c68:', line))
        assert 'ldr' in native_line and 'w8' in native_line and '#0xa8' in native_line
        record = dict(request=request, source_commit=SOURCE, generation=gen,
                      comparison=verdict['comparison'], original_claim_rc=verdict['claim_rc'],
                      rounded_chain=verdict['rounded_chain'], verdict='refused',
                      reason='processing limit', processed=16777217, limit=16777216,
                      endpoint_instruction=instruction_rows[-1].strip(), stats=stats,
                      mapping=mapping, native_disassembly=native_line, index=indexed,
                      object=str(obj), object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
                      proof_object=str(proof), proof_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),
                      retained_log=str(log), log_sha256=hashlib.sha256(log.read_bytes()).hexdigest())
        records.append(record)
        shutil.copyfile(log, OUT / log.name)
        shutil.copyfile(context, OUT / (request + '-context.json'))
        vlogs.append(subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',
                                    str(log)], stdin=subprocess.DEVNULL, capture_output=True,
                                   text=True, check=True).stdout)
        print(request.rsplit('-', 1)[-1], 'retained refusal; B167668 -> P0xc68; processed=16777217; matching_loads=1')

assert len(records) == 2
evidence = dict(source_commit=SOURCE, new_loads=0, new_generations=0, landed=False,
                native_map_reference='/workspaces/kprog-raw/arange112/native-source-map.json',
                records=records)
for directory in [RAW, OUT]:
    (directory / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
    (directory / 'vlog.txt').write_text(''.join(vlogs))
shutil.copyfile(__file__, OUT / 'assess.py')
