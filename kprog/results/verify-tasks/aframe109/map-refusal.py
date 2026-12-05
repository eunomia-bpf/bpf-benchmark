from pathlib import Path
from elftools.elf.elffile import ELFFile
import json, struct, bisect, importlib.util, sys, subprocess, hashlib
R=Path('/workspaces/kprog-raw/aframe108')
OUT=Path('/workspaces/kprog-raw/aframe109')
KEY='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
obj=R/'gen-factor2'/KEY/'trusted_arm64.bpf.o'
proof=obj.with_name('trusted_arm64.proof.o')
with obj.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); x=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',b); strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(off): return strings[off:strings.index(b'\0',off)].decode(errors='replace')
 h=struct.unpack_from('<HBBIIIII',x); off,end=h[3]+h[6],h[3]+h[6]+h[7]; size=struct.unpack_from('<I',x,off)[0]; off+=4; rows=[]
 while off<end:
  sec,n=struct.unpack_from('<II',x,off); off+=8
  for _ in range(n):
   pos,file,line,col=struct.unpack_from('<IIII',x,off); off+=size
   if 'kprobe' in st(sec) and st(line).strip(): rows.append({'B':pos//8,'text':st(line).strip(),'line':col>>10,'file':st(file)})
 rows.sort(key=lambda a:a['B']); at=bisect.bisect_right([a['B'] for a in rows],10524)-1; near=rows[at]
 sections=[s for s in e.iter_sections() if s.name.startswith('kprobe/')]; assert len(sections)==1
 sec=sections[0]; code=sec.data(); neighborhood=[]
 for n in range(10520,10529):
  op,reg,offset,imm=struct.unpack_from('<BBhi',code,n*8)
  neighborhood.append({'B':n,'opcode':f'{op:02x}','dst':reg&15,'src':reg>>4,'off':offset,'imm':imm})
work=Path('/workspaces/repository'); sys.path[:0]=[str(work/'kprog/arm64/micro-prog'),str(work/'kprog')]
spec=importlib.util.spec_from_file_location('receipt_isa',work/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py'); isa=importlib.util.module_from_spec(spec); sys.modules[spec.name]=isa; spec.loader.exec_module(isa)
native=isa.parse_flat_instructions(subprocess.check_output(['llvm-objdump-18','-d',str(proof)],text=True,stdin=subprocess.DEVNULL))
import re
m=re.fullmatch(r'ARM64_SIM_A64_(TBZ|TBNZ)\(ARM64_X(\d+), (\d+), (0x[0-9a-f]+), (0x[0-9a-f]+), arm64_l_[0-9a-f]+\);',near['text'])
assert m is not None, 'Expected generated test-bit macro'
matching=[int(m[4],16)]
i=next(i for i in native if i.addr==matching[0])
assert i.mnemonic==m[1].lower() and i.operands[0] in ('w'+m[2],'x'+m[2])
assert int(i.operands[1].lstrip('#'),0)==int(m[3])
assert int(i.operands[2].split()[0],16)==int(m[5],16)
native_neighborhood=[{'P':hex(i.addr),'mnemonic':i.mnemonic,'operands':i.operands} for i in native if any(abs(i.addr-a)<=24 for a in matching)]
report={'request':KEY,'source_commit':'4ca33db0a51a6c3c7b63a82c4f3b9b15dad24dab','B_sha256':hashlib.sha256(obj.read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256(proof.read_bytes()).hexdigest(),'status':'refused','processed':16777217,'stack_bytes':440,'first_refusal_B':10524,'source':near,'native_addresses':[hex(a) for a in matching],'mapping_note':'Nearest preceding nonempty BTF line; native branch PC, mnemonic, register, bit and target checked. The processing-limit location alone does not identify the state-growth dimension.','source_neighborhood':rows[max(0,at-1):at+2],'native_neighborhood':native_neighborhood,'bytecode_neighborhood':neighborhood,'mapping_parser_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True,stdin=subprocess.DEVNULL).strip(),'mapping_method':'Generated test-bit macro PC checked against retained native proof disassembly'}
(OUT/'refusal-source.json').write_text(json.dumps(report,indent=2)+'\n')
print('B10524 source:',near['B'],'native',report['native_addresses'])
print('B10524 instruction:',next(i for i in neighborhood if i['B']==10524))
print('native matching operation:',[i for i in native_neighborhood if int(i['P'],16) in matching])
