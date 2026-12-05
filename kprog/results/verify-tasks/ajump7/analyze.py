from pathlib import Path
import collections,re,gzip,json,datetime,shutil,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/ajump7/capture');p=R/'full-state.log.gz'
assert p.exists(),'diagnostic buffer absent; inspect guest.log'
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');counts=collections.Counter();instructions={};edges=collections.Counter();pushes=collections.Counter();refusals=[]
def lines():
 with gzip.open(p,'rt',errors='replace') as f:
  for raw in f:
   yield raw.replace('\x00','')
for l in lines():
 m=pat.match(l)
 if m:
  n=int(m[1]);counts[n]+=1;instructions.setdefault(n,l.strip().split(';')[0])
 m=re.search(r'from (\d+) to (\d+)',l)
 if m:edges[(int(m[1]),int(m[2]))]+=1
 if 'push' in l.lower():pushes[l.strip()[:200]]+=1
 if any(t in l for t in ['sequence of','processed ','verification time','stack depth','BPF program is too large']):refusals.append(l.strip()[:400])
branch=collections.Counter({n:c for n,c in counts.items() if ') if ' in instructions[n]})
selected=list(dict.fromkeys(list(range(4780,4821))+[n for n,c in branch.most_common(12)]+[n for n,c in counts.most_common(12)]));selected=[n for n in selected if n in counts]
samples={n:[] for n in selected};seen={n:set() for n in selected};prev=''
for l in lines():
 m=pat.match(l)
 if m and int(m[1]) in samples:
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else prev.strip()
  if state and state not in seen[n] and len(seen[n])<128:seen[n].add(state);samples[n].append(state)
 prev=l
identity=json.loads((R/'identity.json').read_text());source=Path('/workspaces/kprog-raw/ajump6/post-djjiwy.c.gz');source_lines=gzip.open(source,'rt').read().splitlines() if source.exists() else []
mapping={}
with open(identity['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);at=head[3]+head[6];end=at+head[7];size=struct.unpack_from('<I',x,at)[0];at+=4;sections={}
 while at<end:
  name,num=struct.unpack_from('<II',x,at);at+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,at);at+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,col=col&1023))
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 for n in selected:
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([v['B'] for v in rows],idx)-1
  if q<0:continue
  v=dict(rows[q],B=n,section=sec)
  if v['file'].endswith('.c') and source_lines:
   at=min(v['line'],len(source_lines));v['P']=next((l.strip() for l in reversed(source_lines[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',l)),None)
  mapping[n]=v
report={'identity':identity,'diagnostic_only':True,'indexed_verdict_unchanged':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'log_bytes':identity['log_bytes'],'conditional_visits_are_not_exact_pending_push_counts':True,'top_conditional_instructions':[],'top_instructions':[],'from_edges':[dict(source=a,target=b,visits=c) for (a,b),c in edges.most_common(24)],'explicit_push_records':pushes.most_common(24),'refusal_summary':refusals[-10:]}
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
for n in selected:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 item=dict(B=n,visits=counts[n],instruction=instructions[n],source=mapping.get(n),differing={k:sorted(v) for k,v in values.items() if len(v)>1},sample_states=samples[n])
 report['top_instructions'].append(item)
 if n in branch:report['top_conditional_instructions'].append(item)
report['top_conditional_instructions'].sort(key=lambda v:-v['visits']);report['top_instructions'].sort(key=lambda v:-v['visits'])
report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n');(R/'source-map.json').write_text(json.dumps(list(mapping.values()),indent=2)+'\n')
(R/'analysis.done').write_text(report['finished_utc']+'\n')
print('diagnostic complete',report['captured_instruction_visits'],'instruction records',report['distinct_instructions'],'indices',flush=True)
for v in report['top_conditional_instructions'][:5]:print('B',v['B'],'visits',v['visits'],'P',v['source'].get('P') if v['source'] else None,flush=True)
