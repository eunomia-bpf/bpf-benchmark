import sys,json,re,subprocess,gzip
from collections import deque
from pathlib import Path
from elftools.elf.elffile import ELFFile
w=Path('/var/tmp/kprog-worktrees/kprog-xhelparg10');sys.path.insert(0,str(w/'kprog/x86'))
import trusted_specializer as ts
r=Path('/workspaces/kprog-raw/xhelparg8');out=[]
for stage in ('round20','ctx20'):
 for p in sorted((r/stage/'verdicts').glob('*.json')):
  v=json.loads(p.read_text())
  if v['status']=='accepted':continue
  post='post-'+p.stem.split('-post-')[-1];d=r/stage/'gen'/p.stem
  a=json.loads((d/'artifacts.json').read_text())
  with open(d/'trusted_x86.bpf.o','rb') as f: section=next(s.name for s in ELFFile(f).iter_sections() if s['sh_flags'] & 4 and s['sh_size'])
  ins,funcs,end,ro=ts.gen.parse_native_linked_program('trusted_x86',d)
  text=ts.gen.render_program('trusted_x86',ins,funcs,kind=a['context_kind'],exit_addr=end,rodata16=ro,program_section=section,trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
  lines=text.splitlines(); logs=list(deque(gzip.open(p.with_suffix('.log.gz'),'rt',errors='replace'),maxlen=90));idx=[int(m[1]) for l in logs if (m:=re.match(r'(\d+): ',l))][-1]
  dwarf=subprocess.run(['llvm-addr2line-18','-i','-f','-e',str(d/'trusted_x86.bpf.o'),hex(idx*8)],stdin=subprocess.DEVNULL,capture_output=True,text=True).stdout
  out.append(f'{post}: {stage} B{idx}\n{dwarf.strip()}')
  locs=re.findall(r'trusted_x86.bpf.c:(\d+)',dwarf)
  if locs:
   n=int(locs[-1]);near=lines[max(0,n-12):n+2];out.extend(f'{i+max(0,n-12)+1}: {l}' for i,l in enumerate(near))
   labels=list(re.finditer(r'x86_l_([0-9a-f]+):','\n'.join(lines[:n])))
   if labels:
    pc=int(labels[-1][1],16);out.append('P window:');out.extend(f'P+0x{i.addr:x}: {i.raw}' for i in ins if abs(i.addr-pc)<30)
  out.append('Refusal register window:')
  for l in logs[-42:]:
   if len(l)>500:l=l[:500]+' ...'
   out.append(l.rstrip())
(Path('/workspaces/kprog-raw/xhelparg10/origins20.txt')).write_text('\n'.join(out)+'\n')
print('\n'.join(l for l in out if l.startswith(('post-','P+'))))
