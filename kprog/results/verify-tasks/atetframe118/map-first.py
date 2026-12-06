from pathlib import Path
import sys,importlib.util,json,re,struct,bisect,gzip,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe118/array-run');W=Path(sys.argv[1]);KEY='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA';G=R.parent/'array-gen'/KEY
sys.path.insert(0,str(W/'kprog'));spec=importlib.util.spec_from_file_location('source_reader',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);isa=m.gen
from trusted_service import normalize
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');meta=normalize(json.loads(Path(row[5]).read_text()));fs,ro=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),G);fs=m.arm64_section_map_relocations(fs,Path(row[4]),meta['maps'],isa=isa)
text=isa.render_program('trusted_arm64',row[3],fs,m.context_kind(meta['prog_type']),rodata16=ro,linked_exit=True,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size'],allocator_target=m.configured_target()) for x in meta['maps']]);text=m.arm64_masked_ranges(text,fs,isa=isa);text=text.replace('#include "../arm64_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/arm64/arm64_sim_local_bpf.h')));lines=text.splitlines();labels=[];pc=None
for line in lines:
 if match:=re.match(r'^arm64_l_([0-9a-f]+):',line):pc=int(match[1],16)
 labels.append(pc)
with (G/'trusted_arm64.bpf.o').open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data();hl=struct.unpack_from('<I',btf,4)[0];so,sl=struct.unpack_from('<II',btf,16);ss=btf[hl+so:hl+so+sl]
 def st(i):return ss[i:ss.index(b'\0',i)].decode(errors='replace')
 eh=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);p=eh+lo;end=p+ll;rs=struct.unpack_from('<I',ext,p)[0];p+=4;records=[]
 while p<end:
  sec,n=struct.unpack_from('<II',ext,p);p+=8
  for _ in range(n):
   insn,file,line,lc=struct.unpack_from('<IIII',ext,p);p+=rs
   if st(sec)=='kprobe/trusted':records.append(dict(B=insn//8,file=st(file),line=lc>>10,statement=st(line)))
 records.sort(key=lambda x:x['B']);off=[x['B'] for x in records];b=749;x=dict(records[bisect.bisect_right(off,b)-1]);ln=x['line'];matched=ln<=len(lines) and lines[ln-1]==x['statement'];x['P']=hex(labels[ln-1]) if matched and labels[ln-1] is not None else None
 code=e.get_section_by_name('kprobe/trusted').data();opcode,regs,offset,imm=struct.unpack_from('<BBhi',code,b*8)
log=Path(json.loads((R/'load-results.json').read_text())[0]['log']);near=[]
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  q=re.match(r'\s*(\d+):',line)
  if q and 737<=int(q[1])<=749:near.append(line.rstrip())
out=dict(source_commit='e2c3eb841f636d21a381cd996e61186b755db2c4',request='post-BZEDvA',verdict='refused',first_instruction=b,processed=1228,source_record=x,statement_matches=matched,decoded=dict(opcode=opcode,dst=regs&15,src=regs>>4,offset=offset,immediate=imm),checker_window=near,native_proof_sha256=hashlib.sha256((G/'trusted_arm64.proof.o').read_bytes()).hexdigest())
(R/'first-refusal-mapping.json').write_text(json.dumps(out,indent=2)+'\n');print('B',b,'P',x['P'],'line',ln,'exact source statement',matched,'stack offset',offset)
