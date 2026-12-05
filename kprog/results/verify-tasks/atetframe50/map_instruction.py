from pathlib import Path
from elftools.elf.elffile import ELFFile
import sys,json,struct,hashlib,gzip
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe48')
R=Path('/workspaces/kprog-raw/atetframe48')
OUT=Path('/workspaces/kprog-raw/atetframe50')
rows=(R/'requests.tsv').read_text().strip().split('\t')
output=R/'ext/gen'/f'{rows[0]}-{rows[2]}'
obj=output/'trusted_arm64.bpf.o'; target=553676
with obj.open('rb') as f:
 e=ELFFile(f); code=e.get_section_by_name('kprobe/trusted').data()
 opcode,regs,offset,immediate=struct.unpack_from('<BBhi',code,target*8)
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',ext);base=eh[3];lo,ll=eh[6:8];data=ext[base+lo:base+lo+ll];sz=struct.unpack_from('<I',data)[0];pos=4;lines=[]
 while pos<len(data):
  section,num=struct.unpack_from('<II',data,pos);pos+=8
  for i in range(num):
   insn,fn,ln,lc=struct.unpack_from('<IIII',data,pos);pos+=sz
   if string(section)=='kprobe/trusted':lines.append(dict(B=insn//8,file=string(fn),text=string(ln),line=lc>>10,column=lc&1023))
 selected=[l for l in lines if l['B']<=target][-1]
 end=next((l['B'] for l in lines if l['B']>target),len(code)//8)
sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as s
g=s.gen
meta=json.loads(Path(rows[5]).read_text())
functions,rodata=g.parse_native_linked_program(g.Bench('trusted_arm64',rows[3],'raw'),output)
functions=s.arm64_section_map_relocations(functions,Path(rows[4]),meta['maps'],isa=g)
text=g.render_program('trusted_arm64',rows[3],functions,s.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']])
text=s.arm64_masked_ranges(text,functions,isa=g)
rendered=text.splitlines();n=selected['line'];statement=rendered[n-1].strip()
labels=[(i+1,l.strip()) for i,l in enumerate(rendered[:n]) if l.startswith('L') or '/*' in l]
log=Path(json.loads((R/'load-results.json').read_text())[0]['log']);loglines=gzip.open(log,'rt').read().splitlines();i=next(i for i,l in enumerate(loglines) if l.startswith(str(target)+':'))
d=dict(request=rows[2],source_commit='26cf83dd0758f61202e4756642ea159eb3878826',verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10',status='refused',processed=24115,reported_stack=440,allocated_frame=472,instruction=target,instruction_fields=dict(opcode=opcode,dst=regs&15,src=regs>>4,offset=offset,immediate=immediate),reason='invalid func unknown#-1',instruction_evidence=loglines[i-3:i+3],BTF_source=selected,B_range=[selected['B'],end],P_mapping_recovery=dict(method='Render source in memory from retained native proof with candidate generator; no compilation or load',proof=str(output/'trusted_arm64.proof.o'),render_sha256=hashlib.sha256(text.encode()).hexdigest(),line=n,statement=statement,preceding_labels=labels[-4:]))
(OUT/'instruction-evidence.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps({k:d[k] for k in ['request','instruction','P_mapping_recovery']}))
