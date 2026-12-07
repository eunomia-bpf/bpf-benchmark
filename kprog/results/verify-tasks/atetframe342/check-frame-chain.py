from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct, json, sys
r = Path('/workspaces/kprog-raw/atetframe342')
p = next((Path('/workspaces/kprog-raw/atetframe340/gen')).glob('*/trusted_arm64.bpf.o'))
with p.open('rb') as f:
    e = ELFFile(f)
    functions = []
    for symbol in e.get_section_by_name('.symtab').iter_symbols():
        if symbol['st_info']['type'] != 'STT_FUNC' or not isinstance(symbol['st_shndx'], int):
            continue
        sec = e.get_section(symbol['st_shndx'])
        start = symbol['st_value']
        size = symbol['st_size']
        ins = list(struct.iter_unpack('<BBhi', sec.data()[start:start + size]))
        offsets = [off for op, reg, off, imm in ins if op & 7 in (2, 3) and reg & 15 == 10 or (op & 7 == 1 and reg >> 4 == 10)]
        offsets += [ins[n + 1][3] for n, (op, reg, off, imm) in enumerate(ins[:-1]) if op == 191 and reg >> 4 == 10 and (ins[n + 1][0] == 7) and (ins[n + 1][1] == reg & 15)]
        depth = -min(offsets, default=0)
        functions.append(dict(name=symbol.name, frame=depth, rounded=(depth + 31) // 32 * 32))
    call_relocations = []
    for sec in e.iter_sections():
        if sec['sh_type'] != 'SHT_REL':
            continue
        syms = e.get_section(sec['sh_link'])
        call_relocations.extend((syms.get_symbol(rel['r_info_sym']).name for rel in sec.iter_relocations() if rel['r_info_type'] == 10))
    out = dict(functions=functions, call_relocations=sorted(set(call_relocations)), rounded_call_chain=sum((x['rounded'] for x in functions)), scope='Single defined function; external numeric-iterator calls have no bytecode frames.')
    (r / 'candidate-frame-chain.json').write_text(json.dumps(out, indent=2) + '\n')
    pass
    if out['rounded_call_chain'] > 512:
        (r / 'frame-unloaded.json').write_text(json.dumps(out) + '\n')
        sys.exit('Frame exceeds 512 B; bytecode stays unloaded')
    print('rounded call chain', out['rounded_call_chain'])
