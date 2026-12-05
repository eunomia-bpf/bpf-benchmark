from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/arange82');h=json.loads((R/'histogram.json').read_text());targets={r['B'] for r in h['top']}|{193695,193697,193698,193701,193703,193810,194026,194028}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');edge=re.compile(r'^from (\d+) to (\d+): (.*)');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def parse(s):
 ms=list(tok.finditer(s));return {m[1]:s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip() for i,m in enumerate(ms)}
def norm(s):return re.sub(r'(?:(?<=\()|(?<=,))(?:id|ref_obj_id)=\d+,?', '',s).replace('(,','(').replace(',)',')')
state={};observed=collections.Counter();vals={n:collections.defaultdict(collections.Counter) for n in targets};incoming={n:collections.Counter() for n in targets};snap={n:[] for n in targets};origin=None
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=edge.match(line)
  if m:
   a,b=int(m[1]),int(m[2]);observed[a,b]+=1
   state=parse(m[3]);origin=(a,b)
   continue
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);s=parse(line.split(';',1)[1]) if ';' in line else {};state.update(s)
  if n not in targets:continue
  if origin:incoming[n][origin]+=1
  for k,v in state.items():vals[n][k][norm(v)]+=1
  if n==193702 and len(snap[n])<8:snap[n].append(dict(state))
cfg=json.loads((R/'cfg.json').read_text());out=[]
for n in sorted(targets):
 out.append({'B':n,'cfg_predecessors':cfg['predecessors'].get(str(n),[]),'observed_block_entries':[{'from':a,'to':b,'visits':c} for (a,b),c in incoming[n].most_common(12)],'normalized_values':{k:dict(c) for k,c in vals[n].items()},'samples':snap[n]})
(R/'state-families.json').write_text(json.dumps({'diagnostic_only':True,'values_include_latest_logged_block_state_and_instruction_updates':True,'instructions':out,'observed_edges':[{'from':a,'to':b,'visits':c} for (a,b),c in observed.most_common()]},indent=2)+'\n')
for n in [196442,196463,192884,193691,193694,193697,193702,194026]:
 r=next(r for r in out if r['B']==n);print('B',n,'pred',r['cfg_predecessors'],'entry',r['observed_block_entries'][:2])
 for k in ['R0','R4','R5','R6','R7','R9','fp-328','fp-336','fp-384','fp-432']:
  c=r['normalized_values'].get(k,{})
  if c:print(k,len(c),list(c)[:9])
