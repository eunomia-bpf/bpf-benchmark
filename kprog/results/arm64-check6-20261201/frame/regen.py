"""Regenerate B source for one recorded check 6 request with the generator in this checkout.
usage: regen.py <request dir> <out dir>   (writes <out>/b.c, prints stack bytes and pointer words)"""
import json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, '/workspaces/repository/kprog/arm64')
import trusted_specializer as ts
gen = ts.gen
req, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
meta = json.loads((req / 'metadata.json').read_text())
old = (req / 'generated/trusted_arm64.bpf.c').read_text()
shutil.copy(req / 'generated/trusted_arm64.proof.o', out / 'trusted_arm64.proof.o')
functions, rodata = gen.parse_native_linked_program(gen.Bench('trusted_arm64', re.search(r'"symbol": "([^"]*)"', (req / 'generated/artifacts.json').read_text())[1], 'raw'), out)
section = re.search(r'SEC\("([^"]*)"\)\s*\nint trusted', old)[1]
text = gen.render_program('trusted_arm64', re.search(r'"symbol": "([^"]*)"', (req / 'generated/artifacts.json').read_text())[1], functions, ts.context_kind(meta['prog_type']),
    rodata16=rodata, linked_exit=True, program_section=section,
    trusted_map_bindings=[dict(native_symbol=m['name'], value_offset=m.get('value_offset')) for m in meta['maps']])
text = text.replace('#include "../arm64_sim_local_bpf.h"', '#include "/workspaces/repository/kprog/arm64/arm64_sim_local_bpf.h"')
(out / 'b.c').write_text(text)
words = lambda t: len(re.search(r'#define ARM64_SIM_STACK_POINTER_WORDS\(M\) (.*)', t)[1].split('M(')) - 1 if '#define ARM64_SIM_STACK_POINTER_WORDS' in t else -1
print(req.name, 'pointer_words_before', words(old), 'after', words(text), flush=True)
