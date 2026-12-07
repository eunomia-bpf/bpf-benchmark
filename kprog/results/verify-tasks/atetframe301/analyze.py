from pathlib import Path
from collections import Counter, defaultdict
import bisect, gzip, json, re, struct, sys
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe301')
P=Path('/workspaces/kprog-raw/atetframe296/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o')
mode=sys.argv[1] if len(sys.argv)>1 else 'diagnostic'
log=(next((R/'diagnostic').glob('full-state.log.gz')) if mode=='diagnostic' else next(Path('/workspaces/kprog-raw/atetframe299/results/atetframe299-002').glob('*.log.gz')))
with P.open('rb') as f:
 e=ELFFile(f); ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()))
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return strings[i:strings.index(b'\0',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',x);pos=eh[3]+eh[6];end=pos+eh[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;infos=[]
 while pos<end:
  name,n=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(n):
   off,filename,line,col=struct.unpack_from('<IIII',x,pos);pos+=size
   if string(name)=='kprobe/trusted':infos.append(dict(B=off//8,source=string(line),line=col>>10))
infos.sort(key=lambda d:d['B']);positions=[x['B'] for x in infos]
pc=json.loads(Path('/workspaces/kprog-raw/atetframe299/source-pc-map.json').read_text())['labels']
def at(n):
 s=infos[bisect.bisect_right(positions,n)-1];a=next((a for a in reversed(pc) if a['line']<=s['line']),{})
 return dict(B=n,P=a.get('P'),source=s['source'],source_line=s['line'])
counts=Counter();states=defaultdict(lambda: defaultdict(set));samples=defaultdict(list)
pat=re.compile(r'^(\d+): \(([0-9a-f]{2})\)')
edge=re.compile(r'^from (\d+) to (\d+):(?: safe)?(.*)')
tokens=re.compile(r'\b(R\d+(?:_[a-zA-Z]+)?|fp-\d+(?:_[a-zA-Z]+)?)=')
def state(key,text):
 fields=list(tokens.finditer(text))
 if not fields:return
 if len(samples[key])<4:samples[key].append(text.strip())
 for i,m in enumerate(fields):
  value=text[m.end():fields[i+1].start() if i+1<len(fields) else len(text)].strip()
  states[key][m[1]].add(value)
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1
   if n in (81298,81313):
    z=tokens.search(line,m.end())
    if z:state('B'+str(n),line[z.start():])
  m=edge.match(line)
  if m and int(m[2])==81298:state('edge-to-B81298',m[3])
loops=[]
for n,c in counts.items():
 if n>=len(ins):continue
 op,rs,off,imm=ins[n]
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90) and off<0 and 0<=n+1+off<n:
  head=n+1+off;loops.append(dict(latch=at(n),head=at(head),head_visits=counts[head],latch_visits=c))
loops.sort(key=lambda x:(x['head_visits'],x['latch_visits']),reverse=True)
# Capture state fields at the dominant observed loop heads and latches.
selected={v for loop in loops[:3] for v in (loop['head']['B'],loop['latch']['B'])}
selected.difference_update((81298,81313))
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m and int(m[1]) in selected:
   z=tokens.search(line,m.end())
   if z:state('B'+m[1],line[z.start():])
  m=edge.match(line)
  if m and int(m[2]) in selected:state('edge-to-B'+m[2],m[3])
report=dict(request='post-BZEDvA',source_commit='2dd8bc3f028f8affcc7f849010e90a53a7b0dc05',mode=mode,log=str(log),indexed_verdict_unchanged=True,first_refusal=at(25988),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),top=[dict(**at(n),visits=c) for n,c in counts.most_common(20)],loops=loops[:12],fields={k:{f:dict(distinct=len(v),examples=sorted(v)[:4]) for f,v in fs.items()} for k,fs in states.items()},samples=dict(samples))
report['selected_loop']=dict(head=81298,latch=81313,native_range='P0x1984-P0x199c; fused entry P0x1980',loop_live_inputs=['R1 destination map base','R3 invariant native W1 bound','R4 native W9 counter','fp-144 source map base'],state_scope='Recorded fields; a missing field means absent from this log state, not dead.')
(R/(mode+'-summary.json')).write_text(json.dumps(report,indent=2)+'\n')
(R/(mode+'-histogram.tsv')).write_text('B\tvisits\n'+''.join(f'{n}\t{c}\n' for n,c in counts.most_common()))
print(mode,'instruction records',sum(counts.values()),'distinct',len(counts),'most visited',counts.most_common(1))
for key,fs in report['fields'].items():
 print(key,'differing',','.join(f+':'+str(v['distinct']) for f,v in fs.items() if v['distinct']>1))
