import sys,re,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as g
from verifier_shaping import x86_range_identity_declarations
root=Path(sys.argv[1]);out=[]
if root.name != 'round2':
 code=subprocess.check_output(['git','show','264001718d:kprog/x86/micro-prog/generate_micro_sim_proofs.py'],text=True)
 exec(compile(code,g.__file__,'exec'),g.__dict__)
for p in sorted((root/'gen').glob('*/trusted_x86.bpf.o')):
 meta=json.loads((p.parent/'artifacts.json').read_text())
 ins,f,e,ro=g.parse_native_linked_program('trusted_x86',p.parent)
 text=g.render_program('trusted_x86',ins,f,kind='raw',exit_addr=e,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']],kernel_functions={})
 marker=chr(10)+'x86_l_'
 text=text.replace(marker,chr(10)+chr(10).join(x86_range_identity_declarations())+'x86_l_',1)
 src=text.splitlines();native='';fixed={};native_lines={}
 for n,l in enumerate(src,1):
  if '/* 0x' in l:native=l.strip()
  native_lines[n]=native
  if 'X86_SIM_L_CTX_FIXED_LOAD(ctx,' in l:
   fixed[n]=dict(native=native,source=l.strip())
 s=subprocess.check_output(['llvm-objdump-18','-d','--no-show-raw-insn','--line-numbers',str(p)],text=True)
 loc=('',0);hits=[];cause={}
 for l in s.splitlines():
  m=re.match(r'; (/[^:]+):([0-9]+)',l)
  if m:loc=(m[1],int(m[2]))
  m=re.match(r'\s*([0-9]+):\s*(.*)',l)
  if m and int(m[1])==209219:
   cause=dict(B_index=int(m[1]),instruction=m[2],location=loc,native=native_lines.get(loc[1],'') if loc[0].endswith('.bpf.c') else '')
  if m and loc[0].endswith('.bpf.c') and loc[1] in fixed and re.search(r'= \*\(u(?:32|64) \*\)\(r[0-9]+ \+ 0x50\)',m[2]):
   hits.append(dict(B_index=int(m[1]),B_instruction=m[2],**fixed[loc[1]]))
 d=dict(post=p.parent.name.split('-')[-1],B=str(p),reads=hits,budget_location=cause)
 out.append(d)
 print(d['post'], '; '.join(h['native']+' -> B'+str(h['B_index'])+' '+h['B_instruction'] for h in hits))
(root/'context-read-evidence.json').write_text(json.dumps(out,indent=2))
