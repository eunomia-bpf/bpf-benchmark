from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,gzip,re,json,bisect,hashlib
R=Path('/workspaces/kprog-raw/xframe169');old=R.parent/'xframe168'
load=json.loads((old/'load.json').read_text());P=old/'gen2'/(load['generation']['run']+'-'+load['request'])/'trusted_x86.bpf.o'
with P.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('kprobe/trusted').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for i in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,file=string(file),text=string(line),line=lc>>10))
records.sort(key=lambda x:x['B']);keys=[r['B'] for r in records]
source=Path(json.loads((P.parent/'artifacts.json').read_text())['simulator_source']);lines=source.read_text().splitlines()
def mapping(i):
 r=records[bisect.bisect_right(keys,i)-1].copy()
 if r['file'].endswith('trusted_x86.bpf.c') and r['line']:
  label=next((s.strip() for s in reversed(lines[:r['line']]) if re.match(r'x86_l_[0-9a-f]+:',s)),None)
  r['native_label']=label
 return r
def instruction(i):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,i*8)
 return dict(B=i,opcode=hex(op),dst=regs&15,src=regs>>4,offset=off,immediate=imm,source=mapping(i))
log=old/'verdicts'/(P.parent.name+'.log.gz')
with gzip.open(log,'rt',errors='replace') as f:s=f.read()
observations=[]
for line in s.splitlines():
 m=re.match(r'\s*(48675|48677|48678|48683|48827|48829|49051): ',line)
 if m:
  B=int(m[1]);v={}
  for name in ['R1','R2','R3','R9','fp-312']:
   z=re.search(r'(?<![\w-])'+re.escape(name)+r'=(scalar\([^)]*\)|map_value\([^)]*\)|\d+)',line)
   if z:v[name]=z[1]
  observations.append(dict(B=B,values=v,source=mapping(B)))
report=dict(task='xframe169',request=load['request'],generating_commit=load['generating_commit'],verify_source_commit=load['verify_source_commit'],object=str(P),object_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),log=str(log),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),verdict=load['status'],first_refusal_B=49051,reason='processing limit',processed=16777217,processed_limit=16777216,frame_bytes=448,rounded_chain_bytes=load['rounded_chain'],instruction_slots=load['instruction_slots'],comparison=load['comparison'],checker_loads_in_xframe168=load['checker_loads'],new_checker_loads_this_session=0,new_generations_this_session=0,instructions=[instruction(i) for i in [49049,49050,49051,49052,49053]],interval_observations=observations,prior_verdict=dict(commit='6d789e5e7a89e5345215ad48be257488d00e51e7',first_refusal_B=48683,processed=87992,frame_bytes=448),terminal=next(l for l in reversed(s.splitlines()) if l.startswith('processed ')),native_interval_proof=json.loads((old/'interval-proof.json').read_text()))
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('refused B49051 processed=16777217 frame=448')
for i in [49050,49051,49052]:print('mapping',i,mapping(i))
print('interval observations',len(observations))
for o in observations[:3]:print('interval',o['B'],o['values'])
