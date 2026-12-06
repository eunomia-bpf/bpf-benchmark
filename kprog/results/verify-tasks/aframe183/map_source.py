"""Map retained refusal instructions without compiling or loading B."""
from pathlib import Path
import bisect
import hashlib
import importlib.util
import json
import re
import struct
import subprocess
import sys
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/aframe183')
OLD = Path('/workspaces/kprog-raw/aframe180')
PIN = (OLD / 'source-commit.txt').read_text().strip()
subprocess.run(['git', 'diff', '--exit-code', '--quiet', PIN, 'HEAD', '--',
                'kprog/arm64', 'kprog/x86/micro-prog', 'kprog/trusted_generation.py'],
               cwd=ROOT, check=True)
spec = importlib.util.spec_from_file_location('trusted_specializer', ROOT / 'kprog/arm64/trusted_specializer.py')
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
records = json.loads((OLD / 'records.json').read_text())
before = json.loads((OLD / 'before.json').read_text())
aliases = json.loads((OLD / 'native-aliases.json').read_text())
summaries = {line.split('\t')[0]: line.split('\t') for line in (RAW / 'vlog-summary.tsv').read_text().splitlines()}
out = []
for request, record in records.items():
    if not record.get('B'):
        continue
    directory = Path(record['generation']).parent
    artifacts = json.loads((directory / 'artifacts.json').read_text())
    generation = json.loads((directory / 'gen.json').read_text())
    request_row = aliases.get(request, {}).get('after', before['requests'][request]).split('\t')
    native = Path(request_row[4])
    metadata = json.loads(Path(request_row[5]).read_text())
    with open(record['B'], 'rb') as stream:
        candidates = [s.name for s in ELFFile(stream).iter_sections()
                      if s['sh_flags'] & 4 and s.name != '.text']
        assert len(candidates) == 1, candidates
        metadata['section'] = candidates[0]
    native_sha = hashlib.sha256(native.read_bytes()).hexdigest()
    assert native_sha == artifacts['native_sha256'], request
    functions, rodata = m.gen.parse_native_linked_program(m.gen.Bench('trusted_arm64', generation['entry'], 'raw'), directory)
    functions = m.arm64_section_map_relocations(functions, native, metadata['maps'], isa=m.gen)
    text = m.gen.render_program('trusted_arm64', generation['entry'], functions,
        m.context_kind(metadata['prog_type']), rodata16=rodata, linked_exit=True,
        program_section=metadata['section'], trusted_map_bindings=[dict(native_symbol=x['name'],
        value_offset=x.get('value_offset'), map_type=x['map_type'], value_size=x['value_size']) for x in metadata['maps']])
    lines = m.arm64_masked_ranges(text, functions, isa=m.gen).splitlines()
    summary = summaries[record['log']]
    stop = int(summary[2][1:])
    with open(record['B'], 'rb') as stream:
        elf = ELFFile(stream)
        btf = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', btf)
        strings = btf[h[3]+h[6]:h[3]+h[6]+h[7]]
        def string(at):
            return strings[at:strings.index(b'\0', at)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        at, end = h[3]+h[6], h[3]+h[6]+h[7]
        size = struct.unpack_from('<I', ext, at)[0]
        at += 4
        sections = {}
        while at < end:
            name, count = struct.unpack_from('<II', ext, at)
            at += 8
            rows = []
            for _ in range(count):
                offset, filename, source, column = struct.unpack_from('<IIII', ext, at)
                at += size
                rows.append(dict(offset=offset//8, file=string(filename), text=string(source), line=column>>10))
            sections[string(name)] = rows
        main = metadata['section']
        base = elf.get_section_by_name(main).data_size//8
        section = '.text' if stop >= base else main
        offset = stop-base if section == '.text' else stop
        rows = sections[section]
        position = bisect.bisect_right([row['offset'] for row in rows], offset)-1
        assert position >= 0, request
        mapping = dict(rows[position], B=stop, section=section, section_offset=offset)
        line = mapping['line']-1
        mapping['line_matches'] = 0 <= line < len(lines) and lines[line].strip() == mapping['text'].strip()
        if mapping['line_matches']:
            mapping['P'] = next((text.strip() for text in reversed(lines[:line+1]) if re.search(r'/\* 0x[0-9a-f]+:', text)), None)
        else:
            mapping['P'] = None
        checked = [row for group in sections.values() for row in group if row['file'].endswith('trusted_arm64.bpf.c')]
        matching = sum(0 < row['line'] <= len(lines) and lines[row['line']-1].strip() == row['text'].strip() for row in checked)
    result = dict(request=request, source_commit=record['source_commit'], verify_commit=record['verify_commit'],
        mode=record['mode'], B=record['B'], B_sha256=record['B_sha256'],
        P_native=str(native), P_native_sha256=native_sha, entry=generation['entry'],
        proof=str(directory / 'trusted_arm64.proof.o'), metadata=request_row[5],
        source_line_records=len(checked), matching_source_line_records=matching, mapping=mapping)
    out.append(result)
    print(record['post'], summary[1], summary[4], summary[2], flush=True)
    (RAW / 'source-map.json').write_text(json.dumps(out, indent=2)+'\n')
