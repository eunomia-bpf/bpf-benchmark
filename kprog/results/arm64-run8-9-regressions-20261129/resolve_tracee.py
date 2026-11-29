"""Resolve truncated Tracee entries using the kernel's semantic BPF tag."""
from pathlib import Path
import hashlib
import json
import subprocess
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'vendor/build/.tracee-build/arm64/dist/tracee.bpf.o'


def main():
    observed = json.loads((HERE / 'comparison.json').read_text())['apps']['tracee__monitor']
    records = []
    with SOURCE.open('rb') as stream:
        elf = ELFFile(stream)
        syms = elf.get_section_by_name('.symtab')
        for symbol in syms.iter_symbols():
            if symbol.name not in ('tracepoint__raw_syscalls__sys_enter',
                                   'tracepoint__raw_syscalls__sys_exit'):
                continue
            index = symbol['st_shndx']
            section = elf.get_section(index)
            start, size = symbol['st_value'], symbol['st_size']
            raw = section.data()[start:start+size]
            normalized = bytearray(raw)
            relocations = []
            for relsec in elf.iter_sections():
                if relsec['sh_type'] != 'SHT_REL' or relsec['sh_info'] != index:
                    continue
                for reloc in relsec.iter_relocations():
                    offset = reloc['r_offset']-start
                    if offset < 0 or offset >= size:
                        continue
                    target = syms.get_symbol(reloc['r_info_sym']).name
                    if reloc['r_info_type'] != 1 or normalized[offset] != 0x18:
                        raise ValueError(('Unexpected wrapper relocation', symbol.name, offset, target))
                    # libbpf marks an LD_IMM64 map reference as PSEUDO_MAP_FD.
                    # bpf_prog_calc_tag zeroes both immediate halves, retaining src_reg.
                    normalized[offset+1] = (normalized[offset+1] & 15) | 0x10
                    normalized[offset+4:offset+8] = bytes(4)
                    normalized[offset+12:offset+16] = bytes(4)
                    relocations.append(dict(offset=offset, symbol=target))
            tag = hashlib.sha256(normalized).hexdigest()[:16]
            matches = {}
            for run in ('run8', 'run9'):
                matches[run] = [g for g in observed[run]['phases']['post_rejit']['tagged_groups']
                                if g['key'][2] == tag]
            records.append(dict(symbol=symbol.name, section=section.name,
                insn_count=size//8, map_relocations=relocations,
                original_bytes_hex=raw.hex(), tag_input_bytes_hex=normalized.hex(),
                kernel_tag=tag, matches=matches))
    report = dict(source=str(SOURCE),
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        kernel_algorithm='kernel/bpf/core.c:bpf_prog_calc_tag, SHA256 first BPF_TAG_SIZE bytes; map LD_IMM64 immediate halves zeroed.',
        scope='Semantic program tags for the two raw-syscall wrappers; original local CO-RE values retained. Matching observed tags establishes the bytecode group.',
        entries=records)
    (HERE / 'tracee-entry-resolution.json').write_text(json.dumps(report, indent=2)+'\n')
    for entry in records:
        print(entry['symbol'], entry['insn_count'], entry['kernel_tag'],
              {run: len(groups) for run, groups in entry['matches'].items()})


if __name__ == '__main__':
    main()
