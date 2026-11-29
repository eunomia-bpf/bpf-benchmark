"""Compare supplied Tracee P objects without rebuilding or running programs."""
from pathlib import Path
import datetime
import json
import os
import subprocess
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
RAW = Path('/workspaces/kprog-raw/arm64-spark-objects-20261129')
SYMBOLS = ('tracepoint__raw_syscalls__sys_exit', 'sys_exit_init', 'sys_exit_submit')


def read_object(path, label):
    entries = {}
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name('.symtab')
        sections = {s.name: s.data() for s in elf.iter_sections()
                    if s.name in ('.text', '.llvmbc')}
        for name in SYMBOLS:
            matches = [s for s in symbols.iter_symbols() if s.name == name]
            if len(matches) != 1:
                raise RuntimeError((label, name, len(matches)))
            symbol = matches[0]
            start, size = symbol['st_value'], symbol['st_size']
            code = elf.get_section(symbol['st_shndx']).data()[start:start+size]
            relocations = []
            for section in elf.iter_sections():
                if section['sh_type'] != 'SHT_RELA' or section['sh_info'] != symbol['st_shndx']:
                    continue
                for relocation in section.iter_relocations():
                    offset = relocation['r_offset'] - start
                    if 0 <= offset < size:
                        target = symbols.get_symbol(relocation['r_info_sym'])
                        relocations.append(dict(offset=offset, type=relocation['r_info_type'],
                                                symbol=target.name, addend=relocation['r_addend']))
            command = ['llvm-objdump', '-dr', '--disassemble-symbols=' + name, str(path)]
            proc = subprocess.run(command, capture_output=True)
            stem = 'tracee-objects-' + label + '-' + name
            (OUT / (stem + '.stdout')).write_bytes(proc.stdout)
            (OUT / (stem + '.stderr')).write_bytes(proc.stderr)
            proc.check_returncode()
            entries[name] = dict(bytes=size, text_hex=code.hex(), relocations=relocations,
                                 command=command, returncode=proc.returncode,
                                 disassembly=stem + '.stdout')
    return dict(path=str(path), bytes=path.stat().st_size, entries=entries,
                section_bytes={name: len(data) for name, data in sections.items()}), sections


def main():
    os.sched_setaffinity(0, {16, 18})
    destination = OUT / 'tracee-objects-review.json'
    if destination.exists():
        raise RuntimeError('Output already exists: ' + str(destination))
    suffix = 'artifacts/user/native-bpf/arm64/tracee/tracee.native.o'
    paths = dict(run8=RAW / 'root.run8-20261126' / suffix,
                 run9=RAW / 'root.run9-20261129' / suffix,
                 current=ROOT / '.cache/qemu-arm64-root' / suffix)
    records, sections = {}, {}
    for label, path in paths.items():
        records[label], sections[label] = read_object(path, label)
    comparisons = {}
    for label in ('run9', 'current'):
        comparisons[label] = dict(
            whole_object_equal=paths['run8'].read_bytes() == paths[label].read_bytes(),
            sections_equal={name: sections['run8'][name] == data
                            for name, data in sections[label].items()},
            entries={name: dict(
                text_equal=records['run8']['entries'][name]['text_hex'] == records[label]['entries'][name]['text_hex'],
                relocations_equal=records['run8']['entries'][name]['relocations'] == records[label]['entries'][name]['relocations'])
                for name in SYMBOLS})
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  objects=records, comparisons_with_run8=comparisons,
                  scope='Supplied static P and embedded IR bytes only. Installed code follows load-time specialization, map bindings and relocation; static equality does not establish runtime equality or explain timing. No build, guest, map update or benchmark change.')
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(comparisons, indent=2))


if __name__ == '__main__':
    main()
