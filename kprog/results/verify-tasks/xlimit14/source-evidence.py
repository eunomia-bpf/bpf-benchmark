from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,re,gzip,hashlib
R=Path('/workspaces/kprog-raw/xlimit13')
def strings_and_records(obj):
 with open(obj,'rb') as f:
  elf=ELFFile(f);b=elf.get_section_by_name('.BTF').data();x=elf.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def text(offset):return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
 _,_,_,hl,_,_,lo,ll=struct.unpack_from('<HBBIIIII',x);p=hl+lo;size=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
 while p<hl+lo+ll:
  sec,n=struct.unpack_from('<II',x,p);p+=8
  for _ in range(n):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
   if text(sec)=='kprobe/trusted':rows.append(dict(B=off//8,file=text(file),source=text(line),line=col>>10))
 return rows
out={}
for prefix,statefile in [('interval','state.json'),('extent','extent-state.json'),('iter-exit','iter-exit-state.json')]:
 state=json.loads((R/statefile).read_text())
 if state.get('phase')!='complete' or not state.get('log'):continue
 log=gzip.open(state['log'],'rt').read().splitlines();last=[(i,int(m[1])) for i,s in enumerate(log) if (m:=re.match(r'^(\d+):',s))][-1];idx,pc=last;rows=strings_and_records(state['object']);near=[r for r in rows if r['B']<=pc][-2:];labels=[r for r in rows if r['B']<=pc and re.match(r'x86_l_[0-9a-f]+:',r['source'])]
 metrics=re.search(r'processed (\d+) insns.*max_states_per_insn (\d+) total_states (\d+) peak_states (\d+)','\n'.join(log));out[prefix]=dict(source_commit=state['source_commit'],verdict=state['status'],object=state['object'],log=state['log'],refusing_B=pc,source=near,native_label=labels[-1] if labels else None,terminal_log=log[max(0,idx-18):idx+6],metrics=dict(zip(['processed','max_states_per_instruction','total_states','peak_states'],map(int,metrics.groups()))) if metrics else {},bsame=state.get('bsame'),claim_rc=state.get('claim_rc'),index_add_rc=state.get('add_rc'),B_sha256=hashlib.sha256(Path(state['object']).read_bytes()).hexdigest())
(R/'session-instruction-evidence.json').write_text(json.dumps(out,indent=2))
for name,record in out.items():print(name,record['source_commit'][:10],record['verdict'],'B'+str(record['refusing_B']),record['metrics'],[(x['file'].split('/')[-1],x['line'],x['source']) for x in record['source']])
