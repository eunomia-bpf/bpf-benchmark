from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile

def mapping(path, index):
    if index == 'B-':
        return dict(P=None, reason='accepted')
    insn = int(index[1:])
    with Path(path).open('rb') as f:
        elf = ELFFile(f)
        sections = [s for s in elf.iter_sections() if s['sh_flags'] & 4 and s['sh_size']]
        entry = next((s for s in sections if s.name != '.text'))
        if insn * 8 < entry['sh_size']:
            section, offset = (entry.name, insn * 8)
        else:
            section, offset = ('.text', insn * 8 - entry['sh_size'])
        bt = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', bt)
        strings = bt[h[3] + h[6]:h[3] + h[6] + h[7]]

        def string(off):
            return strings[off:strings.index(b'\x00', off)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        data = ext[h[3] + h[6]:h[3] + h[6] + h[7]]
        size = struct.unpack_from('<I', data)[0]
        pos, candidates = (4, [])
        while pos < len(data):
            name, count = struct.unpack_from('<II', data, pos)
            pos += 8
            for _ in range(count):
                at, filename, line, col = struct.unpack_from('<IIII', data, pos)
                pos += size
                if string(name) == section and at <= offset:
                    candidates.append(dict(offset=at, file=string(filename), code=string(line), line=col >> 10))
        if not candidates:
            return dict(P=None, section=section, reason='no preceding BTF line')
        exact = max(candidates, key=lambda v: v['offset'])
        native_lines = [v for v in candidates if v['file'].endswith('trusted_arm64.bpf.c')]
        chosen = max(native_lines, key=lambda v: v['offset']) if native_lines else exact
        labels = []
        for cu in elf.get_dwarf_info().iter_CUs():
            for die in cu.iter_DIEs():
                if die.tag != 'DW_TAG_label':
                    continue
                a = die.attributes
                name = a.get('DW_AT_name')
                line = a.get('DW_AT_decl_line')
                if name and line and name.value.startswith(b'arm64_l_'):
                    labels.append((line.value, name.value.decode()))
        preceding = [x for x in labels if x[0] <= chosen['line']]
        label = max(preceding) if preceding else None
        return dict(P='0x' + label[1].removeprefix('arm64_l_') if label else None, section=section, section_instruction=offset // 8, BTF=exact, native_BTF=chosen, label_line=label[0] if label else None, line_distance=chosen['line'] - label[0] if label else None, method='BTF instruction source line followed by preceding DWARF native label')
