import gzip
import json
import re
import struct
import subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/arange86')
OUT = Path('/workspaces/kprog-raw/arange87')
records = json.loads((RAW / 'final-records.json').read_text())
comparisons = json.loads((RAW / 'candidate-comparison.json').read_text())
evidence = []
for record, comparison in zip(records, comparisons):
    obj = RAW / 'gen' / record['request'] / 'trusted_arm64.bpf.o'
    with obj.open('rb') as stream:
        elf = ELFFile(stream)
        code = elf.get_section_by_name('kprobe/trusted').data()
        btf = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', btf)
        strings = btf[h[3] + h[6]:h[3] + h[6] + h[7]]
        def string(offset):
            return strings[offset:strings.index(b'\0', offset)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        pos = h[3] + h[6]
        end = pos + h[7]
        size = struct.unpack_from('<I', ext, pos)[0]
        pos += 4
        lines = []
        while pos < end:
            name, count = struct.unpack_from('<II', ext, pos)
            pos += 8
            for _ in range(count):
                insn, filename, text, location = struct.unpack_from('<IIII', ext, pos)
                pos += size
                if string(name) == 'kprobe/trusted':
                    lines.append(dict(B=insn // 8, file=string(filename), line=location >> 10,
                                      column=location & 1023, source=string(text)))
        def instruction(index):
            op, regs, off, imm = struct.unpack_from('<BBhi', code, 8 * index)
            return dict(B=index, opcode=op, dst=regs & 15, src=regs >> 4, offset=off, imm=imm)
        def pair(index):
            a, b = instruction(index), instruction(index + 1)
            return (a['opcode'], a['dst'], a['src'], a['offset'], a['imm']) == (0x79, 1, 2, 0, 0) and (b['opcode'], b['dst'], b['src']) == (0x73, 9, 1)
        target = 193220
        first = last = target
        while first >= 2 and pair(first - 2):
            first -= 2
        while pair(last + 2):
            last += 2
        hit = max(i for i, row in enumerate(lines) if row['B'] <= target)
        stats, refusal, last_target, target_records = None, None, None, 0
        with gzip.open(record['log'], 'rt', errors='replace') as log:
            for line in log:
                if line.startswith('processed '): stats = line.strip()
                if line.startswith('BPF program is too large.'): refusal = line.strip()
                if line.startswith(str(target) + ':'):
                    last_target = line.strip()
                    target_records += 1
        lookup = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
                                 'lookup', str(obj), record['context']], capture_output=True, text=True)
        indexed = json.loads(lookup.stdout)
        assert lookup.returncode == 0 and indexed['match'] and indexed['verdict'] == 'refused'
        assert refusal == 'BPF program is too large. Processed 16777217 insn'
        assert lines[hit]['source'].strip() == 'ARM64_SIM_BPF_CALL_bpf_probe_read_user();'
        evidence.append(dict(request=record['request'], app='tetragon', candidate=record['source_commit'],
            verifier_source='c65d03ba6587a59916d4e33853e8757c12664b10',
            object=str(obj), context=record['context'], indexed_key=record['index']['key'],
            indexed_verdict='refused', lookup_exit=lookup.returncode, comparison=comparison['comparison'],
            log=record['log'], refusal=refusal, processed=16777217, limit=16777216,
            statistics=stats, terminal_B=target, terminal_instruction=instruction(target),
            next_instruction=instruction(target+1), terminal_log_line=last_target,
            target_records_in_retained_log=target_records,
            source=lines[hit], next_source=lines[hit+1],
            nearby_sources=lines[max(0,hit-6):hit+2],
            native_P='0xb64', native_instruction='bl 0 <bpf_probe_read_user>',
            native_mapping_evidence=str(RAW/'native-region.json'),
            native_mapping_basis='Call follows the P0xb54 branch and precedes the P0xb68 comparison and branch to P0xbcc.',
            expansion=dict(first_B=first,last_B=last+1,pairs=(last-first)//2+1,
                first_destination_byte=instruction(first+1)['offset'],last_destination_byte=instruction(last+1)['offset'],
                input_map='kprog_unspec',destination_map='.bss.kprog_stac'),
            frame_sections=comparison['sections'], rounded_chain=comparison['rounded_chain']))
stack = subprocess.run(['git','log','-10','--format=%H %s','1e8321608b'],
                       cwd='/workspaces/repository',capture_output=True,text=True,check=True).stdout.splitlines()
report = dict(completion=json.loads((RAW/'completion.json').read_text()),records=evidence,
              saved_stack=stack,saved_directory='/workspaces/kprog-raw/worktrees-saved/kprog-arange86-20261205T233303Z',
              counts={'tetragon':{'before':0,'after':0,'total':15},'tracee':{'before':0,'after':0,'total':6}},
              this_session={'generations':0,'loads':0,'new_claims':0,'production_changes':0})
(OUT/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for row in evidence:
    print(row['request'],row['indexed_verdict'],'processed='+str(row['processed']),
          'B'+str(row['terminal_B']),'P'+row['native_P'],'pairs='+str(row['expansion']['pairs']))
