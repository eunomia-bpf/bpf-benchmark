from pathlib import Path
from elftools.elf.elffile import ELFFile
import json, struct, bisect, re, importlib.util, sys, subprocess, hashlib
ROOT=Path('/workspaces/kprog-raw'); OUT=ROOT/'aframe103'
KEY='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
objects={89:ROOT/'aframe88/gen-slot'/KEY/'trusted_arm64.bpf.o',91:ROOT/'aframe90/gen-slot'/KEY/'trusted_arm64.bpf.o',94:ROOT/'aframe93/tail/gen-slot'/KEY/'trusted_arm64.bpf.o',96:ROOT/'aframe95/gen-slot'/KEY/'trusted_arm64.bpf.o',98:ROOT/'aframe97/gen-slot'/KEY/'trusted_arm64.bpf.o',100:ROOT/'aframe100/gen-slot'/KEY/'trusted_arm64.bpf.o',102:ROOT/'aframe101/gen-clamp'/KEY/'trusted_arm64.bpf.o',103:ROOT/'aframe102/gen-compose'/KEY/'trusted_arm64.bpf.o'}
work=Path('/workspaces/repository');sys.path[:0]=[str(work/'kprog/arm64/micro-prog'),str(work/'kprog')]
spec=importlib.util.spec_from_file_location('aframe102_isa',work/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
proof=objects[102].with_name('trusted_arm64.proof.o');native=isa.parse_flat_instructions(subprocess.check_output(['llvm-objdump-18','-d',str(proof)],text=True))
macros={};native_json=[]
for i in native:
 try:
  e=isa.encode(i,{},{});s=f'ARM64_SIM_RUN_KNOWN_OP3({e.op}, {e.dst}, {e.src}, {e.src2}, {e.src3}, {e.width}, {e.aux}, {e.imm});';macros.setdefault(s,[]).append(hex(i.addr))
 except Exception:pass
 if 0x2ed0<=i.addr<=0x2f50 or 0x3230<=i.addr<=0x32c0:native_json.append({'P':hex(i.addr),'mnemonic':i.mnemonic,'operands':i.operands})

def btf_rows(obj):
 with obj.open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
  h=struct.unpack_from('<HBBIIIII',x);off,end=h[3]+h[6],h[3]+h[6]+h[7];size=struct.unpack_from('<I',x,off)[0];off+=4;rows=[]
  while off<end:
   sec,n=struct.unpack_from('<II',x,off);off+=8
   for _ in range(n):
    pos,file,line,col=struct.unpack_from('<IIII',x,off);off+=size
    if 'kprobe' in st(sec) and st(line).strip():rows.append({'B':pos//8,'text':st(line).strip(),'line':col>>10,'file':st(file)})
  return rows

reports=[]
for task,obj in objects.items():
 r=ROOT/f'aframe{task}';h=json.loads((r/'histogram.json').read_text());rows=btf_rows(obj);positions=[a['B'] for a in rows];top=[]
 for t in h['top']:
  at=bisect.bisect_right(positions,t['B'])-1;near=rows[at];text=near['text'];cand=macros.get(text,[])
  normalized={}
  for register,values in t['differing'].items():
   vals=sorted(set(re.sub(r' refs=\d+','',re.sub(r'id=\d+,?','',v)) for v in values));normalized[register]={'raw_distinct':len(values),'normalized_distinct':len(vals),'examples':vals[:4]}
  top.append({'B':t['B'],'visits':t['visits'],'instruction':t['instruction'],'source':near,'matching_native_addresses':cand,'differences':normalized})
 identity=json.loads((r/'diagnostic/identity.json').read_text());reports.append({'task':f'aframe{task}','object':str(obj),'sha256':hashlib.sha256(obj.read_bytes()).hexdigest(),'source_commit':identity['source_commit'],'visits':h['captured_instruction_visits'],'distinct_instructions':h['distinct_instructions'],'top':top})
(OUT/'capture-comparison.json').write_text(json.dumps({'request':KEY,'native_neighborhood':native_json,'captures':reports,'mapping_note':'Nearest preceding nonempty BTF line; native addresses match the exact decoded macro and may be nonunique.'},indent=2)+'\n')
for j in reports:
 print(j['task'],j['visits'],'top',[(t['B'],t['visits'],t['matching_native_addresses'],list(t['differences'])) for t in j['top'][:3]])
print('native neighborhood',[(i['P'],i['mnemonic'],' '.join(i['operands'])) for i in native_json if 0x3270<=int(i['P'],16)<=0x32a0])
