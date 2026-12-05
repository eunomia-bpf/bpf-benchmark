import sys,json,re
from pathlib import Path
root=Path(sys.argv[1]);r=Path('/workspaces/kprog-raw/xtetlimit40')
sys.path.insert(0,str(root/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as g
G=next((r/'gen').iterdir());art=json.loads((G/'artifacts.json').read_text())
ins,functions,end,rodata=g.parse_native_linked_program('trusted_x86',G)
text=g.render_program('trusted_x86',ins,functions,kind=art['context_kind'],exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']])
selection={}
for pc in ['21ba','21c3','227b','22c2','230a','2349','234d','2351','2355','2359']:
 m=re.search(r'x86_l_'+pc+r':\n\s*__x86_inline_bindings.scalar_first=(\d+)U;\n\s*__x86_inline_bindings.scalar_last=(\d+)U;',text)
 selection['0x'+pc]=[int(x) for x in m.groups()] if m else None
(r/'generated-selection.json').write_text(json.dumps(selection,indent=2))
print(json.dumps(selection))
