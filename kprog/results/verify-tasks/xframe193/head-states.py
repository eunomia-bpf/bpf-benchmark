exec(open('/workspaces/kprog-raw/xframe193/analyze-capture.py').read().split('pattern=re.compile')[0])
import gzip,re,collections
wanted={31894:0x1446,31573:0x13ac,39350:0x8d5}
fields=re.compile(r'(?<!\S)(R\d+(?:_[a-z]+)?|fp-\d+)=')
state={};values=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));seen=collections.Counter()
def update(s,reset=False):
 if reset:state.clear()
 ms=list(fields.finditer(s))
 for i,m in enumerate(ms):
  value=s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()
  value=re.sub(r'\b(?:id|ref_obj_id)=\d+,?','',value)
  value=re.sub(r'\s+(?:refs|R\d+_[a-z]+)=.*','',value)
  state[m[1].split('_')[0]]=value
with gzip.open('/workspaces/kprog-raw/xframe192/diagnostic/full-state.log.gz','rt') as f:
 for l in f:
  m=re.match(r'^from \d+ to (\d+): (.*)',l)
  if m:update(m[2],True);continue
  m=re.match(r'^(\d+): (R\d+.*)',l)
  if m:update(m[2],True);continue
  m=re.match(r'^(\d+): \([a-f0-9]{2}\)',l)
  if m:
   b=int(m[1])
   if ';' in l:update(l.split(';',1)[1])
   if b in wanted:
    seen[b]+=1
    for k,v in state.items():values[b][k][v]+=1
report=[]
for b,p in wanted.items():
 d={'B':b,'P':hex(p),'kind':'cycle_head' if b!=39350 else 'return_join','visits':seen[b],'varying_observed_fields':{k:{'distinct':len(v),'examples':v.most_common(3),'last_examples':list(v)[-3:]} for k,v in values[b].items() if len(v)>1},'constant_observed_fields':{k:next(iter(v)) for k,v in values[b].items() if len(v)==1}}
 report.append(d)
 print(b,hex(p),seen[b],', '.join(k+':'+str(len(v)) for k,v in values[b].items() if len(v)>1))
(R/'head-states.json').write_text(json.dumps(report,indent=2)+'\n')
