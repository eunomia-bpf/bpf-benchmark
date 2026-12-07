from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/atetframe280');p='/workspaces/kprog-raw/atetframe276/results/atetframe276-001/full-state.log.gz'
pat=re.compile(r'^(\d+):');tok=re.compile(r'\b(R\d+(?:_w)?|fp-\d+)=');state={};forms=collections.defaultdict(collections.Counter);whole=collections.Counter();n=0
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  if l.startswith('mark_precise:'):continue
  if l.startswith('from '):state={};s=l.split(':',1)[1]
  elif pat.match(l):s=l.split(';',1)[1] if ';' in l and '(' in l.split(':',1)[1][:8] else l.split(':',1)[1]
  else:continue
  ms=list(tok.finditer(s))
  for i,m in enumerate(ms):state[m[1].removesuffix('_w')]=s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()
  if l.startswith('7821:'):
   n+=1;whole[tuple(sorted(state.items()))]+=1
   for k,v in state.items():forms[k][v]+=1
out=dict(visits=n,distinct_reconstructed_states=len(whole),reconstruction='Most recent branch-state row, updated by per-instruction annotations; retained capture begins mid trace.',form_counts={k:len(v) for k,v in forms.items()},forms={k:dict(v) for k,v in forms.items()})
(R/'release-states.json').write_text(json.dumps(out,indent=2)+'\n')
print('B7821 visits',n,'distinct reconstructed states',len(whole))
for k in sorted(forms,key=lambda k:len(forms[k]),reverse=True)[:6]:print(k,len(forms[k]),forms[k].most_common(3))
