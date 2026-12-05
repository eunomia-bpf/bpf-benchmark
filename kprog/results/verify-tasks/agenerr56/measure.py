from pathlib import Path
import collections,gzip,json,re,struct,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr56')
record=next(iter(json.loads(Path('/workspaces/kprog-raw/agenerr54/records.json').read_text()).values()))
h=json.loads((R/'histogram.json').read_text())
selected=set(x['B'] for x in h['top'][:12])|set(range(19395,19425))
# Include the lowered combined branch and source interval around the former chain.
with open(record['B'],'rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();bh=struct.unpack_from('<HBBIIIII',btf);strings=btf[bh[3]+bh[6]:bh[3]+bh[6]+bh[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];sz=struct.unpack_from('<I',x,p)[0];p+=4;lineinfo={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,fn,ln,lc=struct.unpack_from('<IIII',x,p);p+=sz;rows.append((off//8,lc>>10))
  lineinfo[st(name)]=rows
 main=next(k for k in lineinfo if k!='.text');base=e.get_section_by_name(main).data_size//8
 for sec,rows in lineinfo.items():
  for n,line in rows:
   if 38360<=line<=38450:selected.add(n+(base if sec=='.text' else 0))
 instructions={};preds=collections.defaultdict(list)
 for sec,offset in [(main,0),('.text',base)]:
  s=e.get_section_by_name(sec)
  if s is None:continue
  data=s.data();i=0
  while i<len(data)//8:
   op,regs,off,imm=struct.unpack_from('<BBhi',data,8*i);n=offset+i;step=2 if op==0x18 else 1
   instructions[n]={'opcode':op,'registers':regs,'offset':off,'immediate':imm,'section':sec}
   edges=[]
   if op==0x95:pass
   elif op in (0x05,0x06):edges.append((n+1+off,'jump'))
   elif op==0x85:
    edges.append((n+1,'return_continuation'))
    if regs>>4==1:edges.append((n+1+imm,'call'))
   elif op&7 in (5,6):edges.extend([(n+1,'fallthrough'),(n+1+off,'conditional')])
   else:edges.append((n+step,'fallthrough'))
   for target,kind in edges:preds[target].append({'B':n,'kind':kind})
   i+=step
pattern=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
values={n:collections.defaultdict(collections.Counter) for n in selected};adj={n:collections.Counter() for n in selected};visits=collections.Counter();previous=None;checkpoint=None;checkpoint_edge=None;check_edges={n:collections.Counter() for n in selected}
def add(n,state,origin):
 matches=list(tokens.finditer(state))
 for k,m in enumerate(matches):
  val=state[m.end():matches[k+1].start() if k+1<len(matches) else len(state)].strip()
  values[n][origin+':'+m[1]][val]+=1
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  cm=re.match(r'^from (\d+) to (\d+):\s*(.*)',line)
  if cm:checkpoint=(int(cm[2]),cm[3].strip());checkpoint_edge=int(cm[1]);continue
  m=pattern.match(line)
  if not m:continue
  n=int(m[1]);visits[n]+=1
  if n in selected:
   if previous is not None:adj[n][previous]+=1
   if ';' in line:add(n,line.split(';',1)[1].strip(),'inline')
   if checkpoint and checkpoint[0]==n:
    add(n,checkpoint[1],'checkpoint');check_edges[n][checkpoint_edge]+=1
  previous=n;checkpoint=None
subprocess.run(['python3',str(R/'map_b.py'),*map(str,sorted(selected))],check=True,stdout=subprocess.DEVNULL)
mapping={v['B']:v for v in json.loads((R/'source-map.json').read_text())}
result={'request':record['request'],'source_commit':record['source_commit'],'indexed_verdict_unchanged':True,'captured_instruction_visits':sum(visits.values()),'distinct_instructions':len(visits),'top':[]}
for n in sorted(selected,key=lambda n:(-visits[n],n)):
 result['top'].append({'B':n,'visits':visits[n],'source':mapping[n],'encoding':instructions.get(n),'static_predecessors':preds[n],'logged_predecessor_adjacency':dict(adj[n]),'checkpoint_predecessors':dict(check_edges[n]),'varying_values':{k:dict(v) for k,v in values[n].items() if len(v)>1},'observed_value_cardinalities':{k:len(v) for k,v in values[n].items()}})
(R/'measured-cause.json').write_text(json.dumps(result,indent=2)+'\n')
print('Measured',len(selected),'instructions;',sum(visits.values()),'captured visits')
for x in result['top'][:6]:print('B'+str(x['B']),x['visits'],x['source'].get('P'),','.join(x['varying_values']))
