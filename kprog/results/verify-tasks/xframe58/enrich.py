from pathlib import Path
import json,re,collections,subprocess,hashlib
R=Path('/workspaces/kprog-raw/xframe58');REF=re.compile(r'%[-\w.$]+')
summary=[]
for req,slot,cell in [('post-MtIuQx',494,496),('post-6yvtCV',277,279)]:
 d=json.load(open(R/(req+'-slot.json')));defs={};blocks=collections.defaultdict(list);pred=collections.defaultdict(list);cur='entry';label=re.compile(r'^  ([\w.$-]+):')
 for n,l in enumerate(Path(d['source']).open(),1):
  if l.startswith('body:'):break
  m=label.match(l)
  if m:cur=m[1]
  t=l.strip();m=re.match(r'(%[-\w.$]+) = (.*)',t)
  if m:defs[m[1]]={'expression':m[2].split(', !dbg')[0],'line':n,'block':cur}
  blocks[cur].append((n,t))
  if 'label %' in t:
   for to in re.findall(r'label %([-\w.$]+)',t):pred[to].append(cur)
 def base(v):
  off=0;seen=set();casts=[]
  while v in defs and v not in seen:
   seen.add(v);e=defs[v]['expression']
   m=re.match(r'(?:freeze ptr|freeze i64|inttoptr i64|ptrtoint ptr) ([^ ,]+)',e)
   if m:casts.append(e.split()[0]);v=m[1];continue
   m=re.match(r'(add|sub)(?: (?:nuw|nsw))* i64 ([^,]+), (-?\d+)',e)
   if m:off+=(1 if m[1]=='add' else -1)*int(m[3]);v=m[2];continue
   break
  return dict(base=v,offset=off,definition=defs.get(v),casts=casts)
 for st in d['stores']:st['captured_address']=base(st['value'])
 for rd in d['reads']:
  context=[t for n,t in blocks[rd['block']] if n<rd['line'] and (' = ' in t or t.startswith('br '))]
  for b in pred[rd['block']]:context.extend(t for n,t in blocks[b] if t.startswith('br ') or 'icmp ' in t or ' = and ' in t or ' = lshr ' in t)
  rd['tag_predicate_and_extraction']=context
  values=set()
  for t in context:values.update(REF.findall(t))
  rd['predicate_definitions']={v:defs[v] for v in values if v in defs}
  rd['captured_states']=[{'site':i,'address':d['stores'][i]['captured_address'],'tags':d['stores'][i]['tag_values']} for i in rd['reaching_sites']]
 # Evidence uses conservative known tag bits. A symbolic tag keeps all compatible nibbles.
 d['tag_analysis']='Conservative known-bit analysis; symbolic PHIs and path correlations stay explicit in the definition tables.'
 d['entry_state']='Initial pointer content is unconstrained in this replay; it is observable only through the separately recorded tag predicate.'
 (R/(req+'-slot.json')).write_text(json.dumps(d,indent=1))
 S=Path('/var/tmp/kprog-tmp/xframe58')/req
 if (S/'one.bc').exists():
  p=subprocess.run(['llvm-dis-18',str(S/'one.bc'),'-o',str(S/'ssa.ll')],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
  def counts(path):
   c=collections.Counter()
   for l in path.open():
    if '= alloca ptr,' in l:c['pointer_allocas']+=1
    if 'load volatile ptr,' in l:c['volatile_pointer_reads']+=1
    if 'store volatile ptr ' in l:c['volatile_pointer_stores']+=1
   return dict(c)
  before=counts(S/'one.ll');after=counts(S/'ssa.ll')
  # Before promotion, the selected cell's accesses are already ordinary loads/stores.
  before['pointer_allocas_original']=before['pointer_allocas'];before['selected_accesses_normalized']=len(d['stores'])+len(d['reads'])
  (R/req/'ssa-counts.json').write_text(json.dumps(dict(before=before,after=after),indent=2))
 row=dict(request=req,slot=slot,stores=len(d['stores']),reads=len(d['reads']),constant_tag_sites=sum(len(s['tag_values'])==1 for s in d['stores']),fixed_base_sites=sum(s['fixed_recipe'] is not None for s in d['stores']),single_reaching_capture_reads=sum(len(r['reaching_sites'])==1 and not r['entry_value_reaches'] for r in d['reads']),missing_tag_updates=sum(s['tag_update'] is None for s in d['stores']))
 summary.append(row);print(json.dumps(row))
(R/'evidence-summary.json').write_text(json.dumps(summary,indent=2))
