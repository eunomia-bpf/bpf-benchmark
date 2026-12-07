import csv, re, subprocess, sys
from pathlib import Path
from elftools.elf.elffile import ELFFile

W = Path('/var/tmp/kprog-worktrees/kprog-sweeprest1')
sys.path[:0] = [str(W / 'kprog'), str(W / 'kprog/arm64/micro-prog')]
import generate_micro_sim_proofs as isa
D = Path('/workspaces/kprog-raw/sweeprest1')
rows = list(csv.DictReader((D / 'inventory.tsv').open(), delimiter='\t'))
requests = {r[0] + '-' + r[2]: r for sweep in ('asweep2', 'asweep3')
            for r in csv.reader(open('/workspaces/kprog-raw/' + sweep + '/pilot.tsv'), delimiter='\t')}
for row in rows:
    native = Path(requests[row['request']][4])
    with native.open('rb') as stream:
        elf = ELFFile(stream)
        symbol = next((s for s in elf.get_section_by_name('.symtab').iter_symbols()
                       if s.name == row['entry']), None)
        bounds = (symbol['st_value'], symbol['st_value'] + symbol['st_size']) if symbol else (0, 1 << 64)
    dis = subprocess.check_output(['aarch64-linux-gnu-objdump', '-dr', str(native)], text=True, stdin=subprocess.DEVNULL)
    instructions = isa.parse_flat_instructions(dis)
    text = row['P_mapping']
    matches = []
    for instruction in instructions:
        if not bounds[0] <= instruction.addr < bounds[1]:
            continue
        matched = False
        if 'ARM64_SIM_RUN_KNOWN_OP3(' in text:
            try:
                enc = isa.encode(instruction, {}, {})
                encoded = ','.join((enc.op, enc.dst, enc.src, enc.src2, enc.src3, enc.width, enc.aux, enc.imm))
                actual = text.split('ARM64_SIM_RUN_KNOWN_OP3(', 1)[1].split(');', 1)[0]
                matched = re.sub(r'\s+', '', encoded) == re.sub(r'\s+', '', actual)
            except (ValueError, KeyError, NotImplementedError):
                pass
        helper = re.search(r'ARM64_SIM_BPF_CALL_(\w+)\(', text)
        if helper and instruction.reloc_symbol == helper[1]:
            matched = True
        if matched:
            matches.append(f"{row['entry']}+0x{instruction.addr - bounds[0]:x} (0x{instruction.addr:x}): {instruction.raw}")
    row['native_instruction_candidates'] = ' | '.join(matches) or 'no unique native instruction recovered from retained line record'
with (D / 'inventory.tsv').open('w') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter='\t')
    writer.writeheader()
    writer.writerows(rows)
print('native mapping candidates recorded for', len(rows), 'requests')
