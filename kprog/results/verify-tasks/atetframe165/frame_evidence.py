from pathlib import Path
import bisect, hashlib, json, struct, subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe165')
P=Path('/workspaces/kprog-raw/atetframe163')
key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
obj=P/'gen'/key/'trusted_arm64.bpf.o'
old=Path('/workspaces/kprog-raw/atetframe159/gen')/key/'trusted_arm64.bpf.o'
comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)],stdin=subprocess.DEVNULL,text=True,capture_output=True)
assert comparison.returncode in (0,1),comparison.stderr
(R/'comparison.txt').write_text(comparison.stdout)
result=dict(request='post-BZEDvA',app='tetragon',source_commit='d75956a405a4152942064f39a31af7737f9a3134',verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10',object=str(obj),sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),comparison=comparison.stdout.strip(),generation_exit=int((P/'generate.rc').read_text()),preparation_exit=int((P/'prepare.rc').read_text()),check='static frame bound exceeded before claim or guest load',load_count=0,claim_created=False,sections={})
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;lines={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
   records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,col=col&1023))
  lines[st(name)]=records
 for s in e.iter_sections():
  if not int(s['sh_flags'])&4:continue
  ins=list(struct.iter_unpack('<BBhi',s.data())); accesses=[]
  for n,(op,regs,off,imm) in enumerate(ins):
   if (op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10):
    accesses.append(dict(B=n,opcode=hex(op),dst=regs&15,src=regs>>4,offset=off,imm=imm))
  first=next((a for a in accesses if a['offset'] < -512),None)
  deepest=min(accesses,key=lambda a:a['offset']) if accesses else None
  for a in [first,deepest]:
   if a:
    recs=lines.get(s.name,[]);idx=bisect.bisect_right([r['B'] for r in recs],a['B'])-1
    if idx>=0:a['source']=recs[idx]
  result['sections'][s.name]=dict(instructions=len(ins),deepest_direct_access=deepest,first_beyond_512=first)
relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay')
result['relay_request_present']=any((relay/d/'atetframe163-1.sh').exists() for d in ['req','done'])
result['relay_result_present']=(relay/'res/atetframe163-1.rc').exists()
(R/'frame-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for s,v in result['sections'].items():
 print(s,'instructions',v['instructions'])
 for k in ['first_beyond_512','deepest_direct_access']:
  a=v[k]
  if a:print(k,'B'+str(a['B']),'offset',a['offset'],'source line',a.get('source',{}).get('line'))
print(result['comparison']);print('relay request/result',result['relay_request_present'],result['relay_result_present'])
