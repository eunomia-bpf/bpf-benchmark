import hashlib
import json
import sys
from pathlib import Path

worktree = Path('/var/tmp/kprog-worktrees/kprog-atetframe80')
raw = Path('/workspaces/kprog-raw/atetframe84')
previous = Path('/workspaces/kprog-raw/atetframe82')
output = previous / 'gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
sys.path.insert(0, str(worktree / 'kprog'))
from arm64 import trusted_specializer as ts

row = (previous / 'requests.tsv').read_text().strip().split('\t')
artifacts = json.loads((output / 'artifacts.json').read_text())
metadata = json.loads(Path(row[5]).read_text())
functions, rodata = ts.gen.parse_native_linked_program(
    ts.gen.Bench('trusted_arm64', row[3], 'raw'), output)
functions = ts.arm64_section_map_relocations(
    functions, Path(row[4]), metadata['maps'], isa=ts.gen)
text = ts.gen.render_program(
    'trusted_arm64', row[3], functions, artifacts['context_kind'],
    rodata16=rodata, linked_exit=True, program_section='kprobe/trusted',
    trusted_map_bindings=[dict(native_symbol=m['name'],
                               value_offset=m.get('value_offset'),
                               map_type=m['map_type'], value_size=m['value_size'])
                          for m in metadata['maps']])
text = ts.arm64_masked_ranges(text, functions, isa=ts.gen)
lines = text.splitlines()
mapping = json.loads((raw / 'btf-mapping.json').read_text())
line = mapping['source']['line']
assert lines[line - 1].strip() == mapping['source']['text'].strip()
excerpt = '\n'.join(f'{i+1}: {lines[i]}'
                    for i in range(line - 22, line + 14)) + '\n'
(raw / 'source-mapping.txt').write_text(excerpt)
labels = [(i+1, s.strip()) for i, s in enumerate(lines[:line])
          if s.startswith('arm64_l_') or s.startswith('L') or '/* 0x' in s]
result = dict(method='Render retained native proof with candidate source; no compilation or load',
              source_commit='d454dcbaf408f766a1693404654414f4520b06d3',
              proof=str(output / 'trusted_arm64.proof.o'),
              render_sha256=hashlib.sha256(text.encode()).hexdigest(),
              generated_line=line, statement=lines[line - 1].strip(),
              preceding_labels=labels[-5:])
(raw / 'source-mapping.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result))
