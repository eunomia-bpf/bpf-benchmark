from pathlib import Path
import gzip,re,json,collections
root=Path('/workspaces/kprog-raw/atrframe5'); counters={i:collections.Counter() for i in range(16275,16282)};examples={i:[] for i in counters}; helper=collections.Counter();stateful=collections.Counter()
with gzip.open('/workspaces/kprog-raw/atrframe4/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=re.match(r'(1627[5-9]|1628[01]): (.*)',line)
  if not m:continue
  i=int(m[1]);s=m[2].rstrip()
  if s.startswith('('):
   s=s.split(';',1)[-1].strip() if ';' in s else '<state annotation absent>';s=re.sub(r'id=\d+','id=*',s);s=re.sub(r'refs=[\d,]+','refs=*',s); counters[i][s]+=1
  else:
   vals=re.findall(r'((?:R\d+|fp-\d+)=.*?)(?= (?:R\d+|fp-\d+)=|$)',s)
   for val in vals:stateful[re.sub(r'id=\d+','id=*',val)]+=1
   if len(examples[i])<3:examples[i].append(s)
result={'instruction_post_states':{str(i):[{'state':s,'visits':n} for s,n in c.most_common()] for i,c in counters.items()},'entry_state_samples':examples,'entry_values':[{'state':s,'visits':n} for s,n in stateful.most_common()]}
(root/'state-differences.json').write_text(json.dumps(result,indent=2))
for i,c in counters.items(): print('B%d'%i,'visits',sum(c.values()),'distinct normalized post-states',len(c),'examples',str(c.most_common(2))[:540])
