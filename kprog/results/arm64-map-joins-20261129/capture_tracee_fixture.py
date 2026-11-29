"""Retain the captured Tracee function and relocations as a linker regression input."""
from pathlib import Path
import hashlib
import json
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path('/workspaces/kprog-raw/arm64-spark-objects-20261129/root.run9-20261129/artifacts/user/native-bpf/arm64/tracee/tracee.native.o')
OUTPUT = ROOT / 'kprog/x86/native_lab/native_link/src/testdata/tracee-exit-arm64.json'

with SOURCE.open('rb') as stream:
    elf = ELFFile(stream)
    symbols = elf.get_section_by_name('.symtab')
    functions = [s for s in symbols.iter_symbols() if s.name == 'trace_sys_exit']
    assert len(functions) == 1
    function = functions[0]
    start, size = function['st_value'], function['st_size']
    body = elf.get_section(function['st_shndx']).data()[start:start + size]
    assert len(body) == size == 6144
    relocations = []
    for section in elf.iter_sections():
        if section['sh_type'] != 'SHT_RELA' or section['sh_info'] != function['st_shndx']:
            continue
        for reloc in section.iter_relocations():
            offset = reloc['r_offset'] - start
            if not 0 <= offset < size:
                continue
            target = symbols.get_symbol(reloc['r_info_sym'])
            assert reloc['r_info_type'] in (283, 311, 312)
            relocations.append(dict(offset=offset, name=target.name,
                                    type=reloc['r_info_type'], addend=reloc['r_addend']))
    result = dict(source=str(SOURCE), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                  symbol='trace_sys_exit', source_address=start,
                  body_sha256=hashlib.sha256(body).hexdigest(),
                  words=[int.from_bytes(body[i:i + 4], 'little') for i in range(0, size, 4)],
                  relocations=relocations)
OUTPUT.parent.mkdir(exist_ok=True)
with OUTPUT.open('x') as output:
    output.write(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k not in ('words', 'relocations')}))
print('words', len(result['words']), 'relocations', len(relocations))
