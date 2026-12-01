#!/usr/bin/env python3
"""Executable comparison of each staged P object of the previous-version root with root h's.
Columns: executable section bytes (SHF_EXECINSTR), their sha256, defined function symbols, lines of the disassembly
that name x26 (the register current native-link keeps for the tail-call count; current P is built with -ffixed-x26).
Usage: compare_p.py NEWROOT OUT.tsv
"""
import hashlib, re, subprocess, sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
NEW = Path(sys.argv[1]); H = Path('/workspaces/repository/.cache/qemu-arm64-root'); OUT = Path(sys.argv[2])
N = 'artifacts/user/native-bpf/arm64'
def info(p):
    with p.open('rb') as s:
        e = ELFFile(s); code = b''.join(sec.data() for sec in e.iter_sections() if sec['sh_flags'] & 4 and sec['sh_type'] == 'SHT_PROGBITS')
        funcs = sum(1 for sym in e.get_section_by_name('.symtab').iter_symbols() if sym['st_info']['type'] == 'STT_FUNC' and sym['st_shndx'] != 'SHN_UNDEF')
    dis = subprocess.run(['llvm-objdump-18', '-d', '--no-show-raw-insn', str(p)], capture_output=True, text=True, check=True).stdout
    return len(code), hashlib.sha256(code).hexdigest()[:16], funcs, sum(1 for l in dis.splitlines() if re.match(r'\s+[0-9a-f]+:', l) and re.search(r'\bx26\b', l))
rows = ['app\tobject\tcode_bytes_root_h\tcode_bytes_new\tcode_equal\tfuncs_root_h\tfuncs_new\tx26_lines_root_h\tx26_lines_new']
for app in ('bcc', 'cilium', 'katran', 'otelcol-ebpf-profiler', 'tetragon', 'tracee'):
    for p in sorted((NEW / N / app).glob('*.native.o')):
        h = H / N / app / p.name
        a = info(h) if h.exists() else None; b = info(p)
        rows.append('\t'.join([app, p.name, *(str(a[0]) if a else '-', str(b[0]), str(bool(a) and a[:2] == b[:2]), str(a[2]) if a else '-', str(b[2]), str(a[3]) if a else '-', str(b[3]))]))
    for h in sorted((H / N / app).glob('*.native.o')):
        if not (NEW / N / app / h.name).exists(): rows.append(f'{app}\t{h.name}\t{info(h)[0]}\t-\t-\t-\t-\t-\t-')
OUT.write_text('\n'.join(rows) + '\n'); print(len(rows) - 1, 'rows')
