from pathlib import Path
import sys, importlib.util, json, re, struct, hashlib, gzip, subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe117'); OLD=Path('/workspaces/kprog-raw/atetframe115'); W=Path(sys.argv[1]); target=1247
key='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'; G=OLD/'candidate-gen'/key
candidate='0641e38aac437e541c673a2c083c453ba7611c2c'
paths=['kprog/arm64','kprog/arm64_map_value_provenance.py','kprog/arm64_target_configuration.py','kprog/arm64_target_contract.py','kprog/verifier_shaping.py','kprog/trusted_generation.py','kprog/trusted_service.py']
changed=subprocess.check_output(['git','-C',str(W),'diff','--name-only','HEAD',candidate,'--',*paths],stdin=subprocess.DEVNULL).decode().splitlines()
for name in changed:
 expected=subprocess.check_output(['git','-C',str(W),'show',candidate+':'+name],stdin=subprocess.DEVNULL)
 assert (W/name).read_bytes()==expected,name
with (G/'trusted_arm64.bpf.o').open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 hlen=struct.unpack_from('<I',btf,4)[0];so,sl=struct.unpack_from('<II',btf,16);strings=btf[hlen+so:hlen+so+sl]
 def string(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 eh=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);p=eh+lo;end=p+ll;rs=struct.unpack_from('<I',ext,p)[0];p+=4;records=[]
 while p<end:
  sec,count=struct.unpack_from('<II',ext,p);p+=8
  for _ in range(count):
   insn,file,line,lc=struct.unpack_from('<IIII',ext,p);p+=rs
   if string(sec)=='kprobe/trusted':records.append(dict(B=insn//8,file=string(file),line=lc>>10,statement=string(line)))
 record=max((x for x in records if x['B']<=target),key=lambda x:x['B'])
 window=[x for x in records if abs(x['line']-record['line'])<=20]
 data=e.get_section_by_name('kprobe/trusted').data();bytecode=[]
 for b in range(target-16,target+5):
  op,regs,off,imm=struct.unpack_from('<BBhi',data,b*8);bytecode.append(dict(B=b,opcode=hex(op),dst=regs&15,src=regs>>4,offset=off,immediate=imm))
 (R/'bytecode-instruction-evidence.json').write_text(json.dumps(bytecode,indent=2)+'\n')
 (R/'btf-source-window.json').write_text(json.dumps(window,indent=2)+'\n')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('atetframe117_reader',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);isa=m.gen
from trusted_service import normalize
row=(OLD/'requests.tsv').read_text().splitlines()[0].split('\t');metadata=normalize(json.loads(Path(row[5]).read_text()));native=Path(row[4])
functions,rodata=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),G)
functions=m.arm64_section_map_relocations(functions,native,metadata['maps'],isa=isa)
text=isa.render_program('trusted_arm64',row[3],functions,m.context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section=metadata['section'],trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size'],allocator_target=m.configured_target()) for x in metadata['maps']])
text=m.arm64_masked_ranges(text,functions,isa=isa)
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/arm64/arm64_sim_local_bpf.h')))
lines=text.splitlines();assert lines[record['line']-1]==record['statement'];assert all(lines[x['line']-1]==x['statement'] for x in window)
label=None
for line in lines[:record['line']]:
 if re.match(r'^arm64_l_[0-9a-f]+:',line):label=line.split(':')[0]
assert label is not None
pc=int(label.removeprefix('arm64_l_'),16)
insns=[i for fn in functions.values() for i in fn]
near=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands,relocation=i.reloc_symbol) for i in insns if pc-32<=i.addr<=pc+32]
idx=record['line']-1;start=next(i for i in range(idx,-1,-1) if lines[i].startswith(label+':'))
evidence=dict(request=key,source_commit=candidate,B=target,P=hex(pc),line_record=record,native_instructions=near,source_block=lines[start:idx+1],btf_window_records=len(window),source_mapping_method='Re-render retained native proof with exact candidate source; assert every BTF line record in bounded source window matches its line and statement.')
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
log=gzip.open(json.loads((OLD/'load-results.json').read_text())[0]['log'],'rt',errors='replace').read();ls=log.splitlines();hits=[i for i,l in enumerate(ls) if re.match(r'\s*1247:',l)]
(R/'checker-instruction-context.json').write_text(json.dumps(dict(B=target,records=[ls[max(0,i-7):i+5] for i in hits]),indent=2)+'\n')
proof=G/'trusted_arm64.proof.o';old=Path('/workspaces/kprog-raw/atetframe111/gen')/key/proof.name
identity=dict(new_path=str(proof),new_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),old_path=str(old),old_exists=old.exists())
if old.exists():identity.update(old_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),same=old.read_bytes()==proof.read_bytes())
(R/'native-proof-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
print('Mapped B'+str(target)+' to P'+hex(pc)+'; '+str(len(window))+' exact BTF source-line matches; retained verdict only.')

history=json.loads((R/'stack-slot-history.json').read_text());points=sorted(set(int(re.match(r'(\d+):',x['record'])[1]) for x in history));mapped=[]
for b in points:
 rec=max((x for x in records if x['B']<=b),key=lambda x:x['B']);assert lines[rec['line']-1]==rec['statement'];lb=None
 for line in lines[:rec['line']]:
  if re.match(r'^arm64_l_[0-9a-f]+:',line):lb=line.split(':')[0]
 pos=int(lb.removeprefix('arm64_l_'),16) if lb else None
 mapped.append(dict(B=b,P=hex(pos) if pos is not None else None,line_record=rec,native=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in insns if i.addr==pos]))
(R/'stack-slot-source-mapping.json').write_text(json.dumps(mapped,indent=2)+'\n')
print('Mapped '+str(len(points))+' observed slot accesses to source lines.')

callee=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands,relocation=i.reloc_symbol) for i in insns if 0x13fc<=i.addr<=0x14bc]
(R/'callee-native-evidence.json').write_text(json.dumps(callee,indent=2)+'\n')
restore_hits=[i for i,l in enumerate(ls) if re.match(r'\s*(31545|33783|33811|33946):',l)]
(R/'restore-checker-context.json').write_text(json.dumps(dict(records=[ls[max(0,i-8):i+9] for i in restore_hits]),indent=2)+'\n')
