from pathlib import Path
import bisect,collections,gzip,hashlib,json,re,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit36/diagnostic')
O=Path('/workspaces/kprog-raw/xtetlimit34/reuse')
key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
B=O/'gen'/key/'trusted_x86.bpf.o'
source=Path('/workspaces/kprog-raw/xtetlimit34/trusted_x86.bpf.c').read_text().splitlines()
offsets=[];off=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:off=m[1]
 offsets.append(off)
with B.open('rb') as f:
 e=ELFFile(f);data=e.get_section_by_name('kprobe/trusted').data()
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   bo,fi,li,co=struct.unpack_from('<IIII',x,p);p+=size;ln=co>>10;file=st(fi)
   records.append(dict(B=bo//8,file=file,line=ln,text=st(li),P=offsets[min(ln,len(offsets))-1] if file.endswith('.c') and ln else None))
  sections[st(name)]=records
 rows=sections['kprobe/trusted'];starts=[v['B'] for v in rows]
 def mapping(n):return dict(rows[max(0,bisect.bisect_right(starts,n)-1)],B=n)
 # Record incoming control-flow edges to the measured interval, including remote branches.
 edges=[];targets=set(range(43000,43045))
 for n in range(len(data)//8):
  op,regs,delta,imm=struct.unpack_from('<BBhi',data,n*8)
  if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):
   dest=n+1+delta
   if dest in targets:edges.append(dict(source=n,target=dest,source_mapping=mapping(n),target_mapping=mapping(dest)))
 selected=targets|{v['source'] for v in edges}
 counts=collections.Counter();instructions={};pat=re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
 path=R/'full-state.log';processed=[]
 with path.open(errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if m:
    n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.split(';')[0].strip())
   if line.startswith('processed ') or 'BPF program is too large' in line:processed.append(line.strip()[:250])
 selected|={n for n,c in counts.most_common(16)}
 states=collections.defaultdict(list);seen=collections.defaultdict(set);registers=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
 tokens=re.compile(r'(?<!\S)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
 with path.open(errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if not m or int(m[1]) not in selected:continue
   n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
   if state and state not in seen[n] and len(states[n])<64:seen[n].add(state);states[n].append(state)
   ts=list(tokens.finditer(state))
   for i,t in enumerate(ts):
    value=state[t.end():ts[i+1].start() if i+1<len(ts) else len(state)].strip()
    counter=registers[n][t[1]]
    if value in counter or len(counter)<128:counter[value]+=1
 report=json.loads((R/'identity.json').read_text())|dict(log_bytes=path.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),processed_lines=processed,control_edges=edges,histogram=dict(counts.most_common()),measured=[])
 for n in sorted(selected):
  if n not in counts:continue
  differing={k:dict(v) for k,v in registers[n].items() if len(v)>1}
  report['measured'].append(mapping(n)|dict(visits=counts[n],instruction=instructions[n],differing=differing,sample_states=states[n]))
 (R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
 summary={k:v for k,v in report.items() if k not in ('histogram','measured')}
 summary['top_instructions']=[dict(B=n,visits=c,P=mapping(n)['P']) for n,c in counts.most_common(16)]
 summary['measured']=[{k:v for k,v in z.items() if k not in ('sample_states','text')} for z in report['measured']]
 (R/'diagnostic-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(dict(captured_instruction_visits=report['captured_instruction_visits'],distinct_instructions=len(counts),top=summary['top_instructions'][:6],measured_B43028=next((z for z in summary['measured'] if z['B']==43028),None)))[:2000])
