from pathlib import Path
import gzip,re,json,collections,sys
sys.path.insert(0,'/workspaces/kprog-raw/agenerr195')
from map_candidate import location
R=Path('/workspaces/kprog-raw/agenerr195')
source=Path('/workspaces/kprog-raw/agenerr195/diagnostic/full-state.log.gz')
sites={v['B'] for v in json.loads((R/'loop-sites.json').read_text())}; histogram=json.loads((R/'histogram.json').read_text()); heads=[v['B'] for v in sorted((v for v in histogram['top'] if v['B'] in sites), key=lambda v:v['visits'],reverse=True)[:3]]
tokens=re.compile(r'(?<![a-z_])(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
paired={h:collections.defaultdict(lambda: {'next':[], 'backedge':[]}) for h in heads}
counts=collections.Counter();states={h:{'next':[],'backedge':[]} for h in heads}
def parse(s):
 matches=list(tokens.finditer(s));out={}
 for i,m in enumerate(matches):
  v=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)].strip()
  v=re.sub(r' refs=.*','',v)
  v=re.sub(r'(?:ref_obj_id|ref_id|id)=\d+(?:[+-]\d+)?,?', '',v)
  v=v.replace('(,','(')
  out[m[1]]=v
 return out
with gzip.open(source,'rt',errors='replace') as f:
 for l in f:
  m=re.match(r'^(\d+): \(85\) call bpf_iter_num_next',l)
  if m:counts[int(m[1])]+=1
  m=re.match(r'^from (\d+) to (\d+): (.*)',l)
  if not m:continue
  a,b=int(m[1]),int(m[2])
  for h in heads:
   kind='next' if a==h and b==h+1 else 'backedge' if b==h-2 else None
   if kind:
    state=parse(m[3]); states[h][kind].append(state)
    ref=re.search(r'fp-8=iter_num\(ref_id=(\d+),',m[3])
    if ref: paired[h][ref[1]][kind].append(state)
report={'source_commit':'ce148f32982bddb5c75a55a8a38d68a0d3321f4d','request':'post-xKDiTz','capture':'/workspaces/kprog-raw/agenerr195/diagnostic/full-state.log.gz','ranking':'instruction call records in rotating capture; safe records counted separately by snapshot count','heads':[]}
for h in heads:
 groups=states[h];values=collections.defaultdict(set)
 for group in groups.values():
  for s in group:
   for k,v in s.items():values[k].add(v)
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 within=collections.defaultdict(set)
 for groupset in paired[h].values():
  allstates=groupset['next']+groupset['backedge']
  if not groupset['next'] or not groupset['backedge']: continue
  for k in set().union(*(s.keys() for s in allstates)):
   vals={s[k] for s in allstates if k in s}
   if len(vals)>1:within[k].update(vals)
 loc=location(h)
 row={'B':h,'P':loc.get('native_label','').removeprefix('arm64_l_'),'call_records':counts[h],'snapshots':{k:len(v) for k,v in groups.items()},'location':loc,'differing':differing,'within_reference_differing':{k:sorted(v) for k,v in within.items()},'paired_references':len(paired[h]),'first_active_next':next((s for s in groups['next'] if 'active' in s.get('fp-8','')),None),'first_backedge':groups['backedge'][0] if groups['backedge'] else None}
 report['heads'].append(row)
 print('B'+str(h),'P0x'+row['P'],'calls',counts[h],'snapshots',row['snapshots'],'varying',','.join(differing))
(R/'loop-head-evidence.json').write_text(json.dumps(report,indent=2)+'\n')

prior=json.loads(Path('/workspaces/kprog-raw/agenerr193/loop-head-evidence.json').read_text()); old={v['P']:v for v in prior['heads']}; comparison=[]
for row in report['heads']:
 before=old.get(row['P']); comparison.append(dict(P=row['P'],current_B=row['B'],current_call_records=row['call_records'],previous_B=before['B'] if before else None,previous_call_records=before['call_records'] if before else None,current_within_reference_differing=row['within_reference_differing'],previous_within_reference_differing=before['within_reference_differing'] if before else None))
(R/'head-comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')

prior_totals=json.loads(Path('/workspaces/kprog-raw/agenerr193/head-totals.json').read_text())
head_rows=[]
for site in json.loads((R/'loop-sites.json').read_text()):
 loc=site.get('location',{});head_rows.append(dict(B=site['B'],P=loc.get('native_label') or site.get('P'),visits=counts[site['B']]))
current=dict(capture='agenerr195',source_commit='ce148f32982bddb5c75a55a8a38d68a0d3321f4d',total_loop_head_visits=sum(x['visits'] for x in head_rows),heads=head_rows)
(R/'head-totals.json').write_text(json.dumps(prior_totals+[current],indent=2)+'\n')
print('head visit series', [x['total_loop_head_visits'] for x in prior_totals+[current]])
