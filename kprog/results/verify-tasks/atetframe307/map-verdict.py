from pathlib import Path
import sys,json,struct,re,bisect,subprocess,importlib.util
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe307');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe307')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('task_specializer',W/'kprog/arm64/trusted_specializer.py');sp=importlib.util.module_from_spec(spec);spec.loader.exec_module(sp);isa=sp.gen
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2]
G=Path('/workspaces/kprog-raw/atetframe304/gen')/key
functions,rodata=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),G)
from trusted_service import normalize
meta=normalize(json.loads(Path(row[5]).read_text()))
from verifier_shaping import arm64_section_map_relocations,arm64_masked_ranges
functions=arm64_section_map_relocations(functions,Path(row[4]),meta['maps'],isa=isa)
bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size'],allocator_target=sp.configured_target()) for m in meta['maps']]
text=isa.render_program('trusted_arm64',row[3],functions,'raw',rodata16=rodata,linked_exit=True,program_section=meta['section'],trusted_map_bindings=bindings)
text=arm64_masked_ranges(text,functions,isa=isa)
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/arm64/arm64_sim_local_bpf.h')))
source=text.splitlines();native={};pc=None
for n,line in enumerate(source,1):
 m=re.match('arm64_l_([0-9a-f]+):',line)
 if m:pc='0x'+m[1]
 native[n]=pc
with (G/'trusted_arm64.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;rows=[]
 while pos<end:
  name,num=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,pos);pos+=size
   if st(name)!='kprobe/trusted':continue
   t=st(line);ln=col>>10;valid=0<ln<=len(source) and source[ln-1].strip()==t.strip()
   rows.append(dict(B=off//8,line=ln,text=t,P=native.get(ln) if valid else None,source_line_matches=valid))
keys=[r['B'] for r in rows];loc=rows[bisect.bisect_right(keys,54705)-1]
proof=G/'trusted_arm64.proof.o';disasm=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(proof)],text=True)
insns=isa.parse_flat_instructions(disasm)
from arm64_map_value_provenance import map_value_intervals
facts=map_value_intervals(isa,insns,bindings)
targets={pc:dict(instruction=next(i.raw for i in insns if i.addr==pc),register_facts={k:v for k,v in facts.get(pc,{}).items() if isinstance(k,str)}) for pc in [0x1760,0x1768,0x1a54,0x1aa4,0x1b3c]}
summary=dict(source_commit='51466d1844db96c051996795173f861e30bac81d',verify_commit='f55068655d978551b0ed876817f976d2fa2e3992',verdict='refused',loads=1,B=54705,processed=3400277,jumps=65537,frame=416,location=loc,source_line_records=len(rows),matching_lines=sum(r['source_line_matches'] for r in rows),native_facts=targets)
(R/'inherited-verdict-evidence.json').write_text(json.dumps(summary,indent=2)+'\n');(R/'inherited-source-map.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['native_facts','location']}));print('mapped location',loc)
