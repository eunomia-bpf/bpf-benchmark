import sys,json,os
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit68');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
P=Path('/workspaces/kprog-raw/xtetlimit66/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,functions,end,ro=g.parse_native_linked_program('trusted_x86',P)
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/xtetlimit66/requests.tsv').read_text().split('\t');m=normalize(json.load(open(row[5])))
s=g.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])

import re,json

lines=s.splitlines();sources={}
evidence=json.loads(Path('/workspaces/kprog-raw/xtetlimit68/new-instruction-evidence.json').read_text())
for row in evidence['source_records']:
    if not row['file'].endswith('trusted_x86.bpf.c'):
        continue
    matches=[j for j,line in enumerate(lines) if line.strip()==row['line'].strip()]
    assert matches
    j=min(matches,key=lambda j:abs(j+1-row['source_line']))
    native=next((line.strip() for line in reversed(lines[:j+1]) if re.search(r'/\* 0x[0-9a-f]+:',line)),None)
    sources[str(row['B'])]=dict(P=native,text=lines[j].strip(),BTF_line=row['source_line'],rendered_line=j+1)
Path('/workspaces/kprog-raw/xtetlimit68/new-source-map.json').write_text(json.dumps(sources,indent=2)+'\n')
print(json.dumps(sources))
