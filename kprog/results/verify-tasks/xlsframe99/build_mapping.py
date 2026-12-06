from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,sys,re,bisect
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe99');sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
B=Path(sys.argv[1]);summary=Path(sys.argv[2]);dest=Path(sys.argv[3]);old=len(sys.argv)>4
if old:
 import x86_word_copy
 x86_word_copy.lower_word_copies=lambda text,*a,**kw:text
ins,functions,end,rodata=t.gen.parse_native_linked_program('trusted_x86',B.parent)
ctx=json.loads(Path('/workspaces/kprog-raw/xlsframe93/context.json').read_text())
s=t.gen.render_program('trusted_x86',ins,functions,kind=t.context_kind(2),exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in ctx['maps']])
s=t.x86_affine_ranges(s,[ins,*functions.values()],isa=t.gen)
s=s.replace('\nx86_l_','\n'+'\n'.join(t.x86_range_identity_declarations())+'x86_l_',1)
lines=s.splitlines();native='';P={}
for n,l in enumerate(lines,1):
 if '/* 0x' in l:native=l.strip()
 P[n]=native


import gzip,collections
R=Path('/workspaces/kprog-raw/xlsframe99')
sys.path.insert(0,'/workspaces/kprog-raw/xlsframe98/diagnostic')
from btf_lines import records
by_source=collections.defaultdict(list)
for j,text in enumerate(lines,1):by_source[text.strip()].append(j)
rows=[]
for at,line,source in records['kprobe/trusted']:
 match=0<line<=len(lines) and lines[line-1].strip()==source.strip()
 unique=by_source[source.strip()]
 resolved=line if match else unique[0] if len(unique)==1 else None
 rows.append(dict(BTF_B=at,line=line,source=source,P=P.get(resolved) if resolved else None,resolved_line=resolved,mapping_basis='same line and source' if match else 'unique source match' if resolved else 'unresolved'))
with gzip.open(R/'btf-native-map.json.gz','wt') as f:json.dump(rows,f)
print('mapped',sum(x['P'] is not None for x in rows),'of',len(rows))
