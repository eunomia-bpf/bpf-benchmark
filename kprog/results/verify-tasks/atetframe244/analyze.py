import bisect,collections,gzip,hashlib,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/atetframe244');old=Path('/workspaces/kprog-raw/atetframe236')
rec=json.loads(Path('/workspaces/kprog-raw/atetframe231/load-results.json').read_text())[0]
mapping=json.loads((R/'source-map.json').read_text());sections=mapping['sections'];main=mapping['main'];base=mapping['base']
def loc(n):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([r['B'] for r in rows],idx)-1
 return dict(rows[q],B=n,section=sec) if q>=0 else {'B':n,'section':sec}
c=json.loads((R/'diagnostic/counters.json').read_text())
ident=json.loads((R/'diagnostic/identity.json').read_text())
counts=collections.Counter({int(k):v for k,v in c['counts'].items()})
total_slots=mapping['total_slots']
assert sum(counts.values())==c['total']
assert not counts or max(counts)<total_slots
stats=(R/'diagnostic/trace-stats.txt').read_text()
errors=[int(x.split(':',1)[1]) for x in stats.splitlines() if x.startswith(('overrun:','dropped events:','commit overrun:'))]
coverage=c['total']==16777217 and c['sequence_gaps']==0 and c['first_sequence']==0 and c['last_sequence']==16777216 and bool(errors) and not any(errors)
grouped=collections.Counter()
sites=collections.defaultdict(list)
for n,count in counts.items():
 r=loc(n);key=(r['section'],r.get('P','unmapped'),r.get('native',r.get('text','')))
 grouped[key]+=count;sites[key].append((n,count))
top=grouped.most_common(3)
selected={n for k,_ in top for n,_ in sorted(sites[k],key=lambda x:-x[1])[:3]}
states=collections.defaultdict(collections.Counter)
instructions={}
statepat=re.compile(r'^(\d+): (R\d.*)')
instpat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(old/'diagnostic/full-state.log.gz','rt',errors='replace') as log:
 for line in log:
  m=statepat.match(line)
  if m and int(m[1]) in selected:states[int(m[1])][m[2].strip()]+=1
  m=instpat.match(line)
  if m and int(m[1]) in selected:instructions.setdefault(int(m[1]),line.strip().split(';')[0])
def differences(n):
 fields=collections.defaultdict(collections.Counter)
 for state,multiplicity in states[n].items():
  parts=re.split(r'\b(R\d+(?:_[wl])?|fp-\d+)=',state)
  for i in range(1,len(parts),2):fields[parts[i]][parts[i+1].strip()]+=multiplicity
 return {k:{'distinct_values':len(v),'most_common':v.most_common(4)} for k,v in fields.items() if len(v)>1}
report={'request':rec['key'],'source_commit':rec['source_commit'],'verify_commit':rec['verify_commit'],'B':rec['B'],'B_sha256':hashlib.sha256(Path(rec['B']).read_bytes()).hexdigest(),'identity':ident,'full_run_coverage_validated':coverage,'total_visits':c['total'],'distinct_instructions':len(counts),'instruction_slots':total_slots,'zero_visit_slots':total_slots-len(counts),'state_scope':'Incoming states are from the retained 805395-visit rotating tail, not the new whole-run counter. Absence in that tail provides no incoming-state evidence.','top_regions':[]}
for k,v in top:
 group={'section':k[0],'P':k[1],'native':k[2],'visits':v,'sites':[]}
 for n,count in sorted(sites[k],key=lambda x:-x[1])[:3]:
  group['sites'].append(dict(loc(n),visits=count,instruction=instructions.get(n),tail_state_records=sum(states[n].values()),tail_unique_states=len(states[n]),tail_state_samples=states[n].most_common(3),tail_state_differences=differences(n)))
 report['top_regions'].append(group)
report['source_groups']=[dict(section=k[0],P=k[1],native=k[2],visits=v) for k,v in grouped.most_common()]
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
complete={'source_commit':rec['source_commit'],'request':rec['key'],'total':c['total'],'sequence':{k:c[k] for k in ['first_sequence','last_sequence','sequence_gaps']},'counts':{str(n):counts[n] for n in range(total_slots)}}
with gzip.open(R/'complete-instruction-counts.json.gz','wt') as out:json.dump(complete,out)
for r in report['top_regions']:print(r['P'],r['native'][:80],r['visits'],[(s['B'],s['visits'],s['tail_unique_states']) for s in r['sites']])
print('coverage',coverage,'visits',c['total'],'slots',total_slots)
