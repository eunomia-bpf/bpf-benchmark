from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,sys,re,bisect
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe101');sys.path.insert(0,str(W/'kprog/x86'))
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

occurrences=[]
for n,line in enumerate(lines):
 if '__x86_word_iter & ' not in line:continue
 preceding=next((x.strip() for x in reversed(lines[:n]) if '/* 0x' in x),None)
 following=next((x.strip() for x in lines[n:] if '/* 0x' in x),None)
 occurrences.append(dict(rendered_line=n+1,preceding_native=preceding,first_native_in_loop=following,index_expression=line.strip()))
dest.write_text(json.dumps(dict(counted_word_copies=len(occurrences),sites=occurrences),indent=2)+'\n')
print(json.dumps(dict(counted_word_copies=len(occurrences),first_native_in_loops=[x['first_native_in_loop'] for x in occurrences])))
