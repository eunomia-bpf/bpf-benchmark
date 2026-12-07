from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,bisect,json,gzip,re,hashlib,subprocess
R=Path('/workspaces/kprog-raw/xlsframe124');O=Path('/workspaces/kprog-raw/xlsframe122/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v');B=O/'trusted_x86.bpf.o';S=Path('/var/tmp/kprog-tmp/xlsframe124/candidate.c');src=S.read_text().splitlines();stop=383991
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',b,pos)[0];pos+=4;rows=[]
 while pos<end:
  si,n=struct.unpack_from('<II',b,pos);pos+=8
  for _ in range(n):
   off,fi,li,lc=struct.unpack_from('<IIII',b,pos);pos+=size
   if st(si)=='kprobe/trusted':rows.append(dict(B=off//8,file=st(fi),text=st(li),line=lc>>10))
 main=e.get_section_by_name('kprobe/trusted').data();insn=struct.unpack_from('<BBhi',main,stop*8)
row=max((r for r in rows if r['B']<=stop),key=lambda r:r['B']);line=row['line'];row['source_line_matches']=src[line-1].strip()==row['text'].strip()
if not row['source_line_matches']:
 choices=[i for i in range(max(1,line-32),min(len(src),line+32)) if src[i-1].strip()==row['text'].strip()]
 if len(choices)!=1:raise ValueError(('ambiguous source match',choices))
 line=choices[0];row['reconstructed_line']=line
native={};native_line=None
for i,l in enumerate(src[:line],1):
 m=re.search(r'^x86_l_([0-9a-f]+):',l)
 if m:native=dict(P='0x'+m[1]);native_line=i
 m=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',l)
 if m:native=dict(P=m[1],native=m[2]);native_line=i
paddr=int(native['P'],16)
dis=subprocess.run(['objdump','-d','-Mintel',f'--start-address={paddr}',f'--stop-address={paddr+16}',str(O/'trusted_x86.proof.o')],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
match=next(l for l in dis.stdout.splitlines() if re.match(r'\s*'+format(paddr,'x')+':',l))
native['native']=match.split('\t')[-1].strip();row.update(native)
log=Path('/workspaces/kprog-raw/xlsframe122/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz')
t=gzip.open(log,'rt',errors='replace').read();tail=t.splitlines()[-25:]
previous=json.loads(Path('/workspaces/kprog-raw/xlsframe122/instruction-evidence.json').read_text())
x=dict(request='post-LSEu4v',application='tracee',source_commit='939827e048755e57a8f76f1e5d02c48a43173931',B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),native_sha256=json.loads((O/'artifacts.json').read_text())['native_sha256'],verdict='refused',existing_load_count=1,new_generation_count=0,new_load_count=0,log=str(log),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),first_refusal_B=stop,instruction='w1 = 0',instruction_encoding=list(insn),message='BPF program is too large. Processed 16777217 insn',processed=16777217,processing_limit=16777216,stack_bytes=512,rounded_chain_bytes=512,source_mapping=row,mapping_scope='Nearest preceding BTF line record at B383989; native label recovered from matching candidate-generated source text and instruction decoded from the retained native proof object. B383991 has no exact BTF line entry.',source_excerpt=[dict(line=i,text=src[i-1]) for i in range(native_line,min(len(src),line+5)+1)],type_interval=dict(native_register='r12d',native_write_width_bits=32,native_result_type='unsigned 32-bit scalar, zero-extended to the 64-bit register',native_result_interval=[0,4294967295],retained_checker_R2_before_stop='scalar(id=1083451,smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff))',stop_register='w1',stop_constant=0,diagnosis='Global processing limit; no type or interval error is reported at this stopping instruction.'),checker_tail=tail,prior=dict(source='b936e3aadfc0fa77b3603485512552673d38bd26',B=486613,P='0x76b2',processed=1057677,message=previous['message'],rounded_chain_bytes=512),interpretation='The new run stops at a global processing limit. It does not establish reachability or acceptance of the earlier decoder site.',next_step='One permitted processing-limit state capture for this exact retained B, using the indexed verdict as-is; histogram visits per instruction and native P before choosing a semantics-preserving lowering change.')
(R/'instruction-evidence.json').write_text(json.dumps(x,indent=2)+'\n')
print(json.dumps(dict(source_mapping=row,type_interval=x['type_interval']),indent=2))
