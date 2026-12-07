"""Summarize one exact-object diagnostic; preserve its indexed ordinary verdict."""
import bisect,collections,gzip,hashlib,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/atetframe256');D=R/'diagnostic'
rec=json.loads(Path('/workspaces/kprog-raw/atetframe254/load-results.json').read_text())[0]
rec.update(source_commit='4778e5856e60d204b7dc10378210895057f62e27',verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10')
mapping=json.loads((R/'source-map.json').read_text());sections=mapping['sections'];main=mapping['main'];base=mapping['base']
starts={k:[r['B'] for r in rows] for k,rows in sections.items()}
def loc(n):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n
 q=bisect.bisect_right(starts.get(sec,[]),idx)-1
 return dict(sections[sec][q],B=n,section=sec) if q>=0 else {'B':n,'section':sec}
ident=json.loads((D/'identity.json').read_text());c=json.loads((D/'counters.json').read_text())
assert ident['B_sha256']==mapping['B_sha256']==hashlib.sha256(Path(rec['B']).read_bytes()).hexdigest()
counts=collections.Counter({int(k):v for k,v in c['counts'].items()})
assert sum(counts.values())==c['total'] and max(counts,default=0)<mapping['total_slots']
stats=(D/'trace-stats.txt').read_text()
errors=[int(x.split(':',1)[1]) for x in stats.splitlines() if x.startswith(('overrun:','dropped events:','commit overrun:'))]
coverage=bool(ident['coverage_ok'] and ident['status_ok'] and c['total']==16777217 and c['sequence_gaps']==0 and c['first_sequence']==0 and c['last_sequence']==16777216 and errors and not any(errors))
grouped=collections.Counter();sites=collections.defaultdict(list)
for n,count in counts.items():
 r=loc(n);key=(r['section'],r.get('P','unmapped'),r.get('native',r.get('text','')))
 grouped[key]+=count;sites[key].append((n,count))
top=grouped.most_common(5)
selected={n for k,_ in top for n,_ in sorted(sites[k],key=lambda x:-x[1])[:3]}
# Track the terminal source operation and its compiled copies.
terminal_pc=loc(88054).get('P')
selected.update(n for n in counts if loc(n).get('P')==terminal_pc)
states=collections.defaultdict(collections.Counter);instructions={};records=0
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): (R\d.*)',line)
  if m:
   records+=1
   if int(m[1]) in selected:states[int(m[1])][m[2].strip()]+=1
  m=re.match(r'^(\d+): \([a-f0-9]{2}\) ',line)
  if m and int(m[1]) in selected:instructions.setdefault(int(m[1]),line.strip().split(';')[0])
def differences(n):
 fields=collections.defaultdict(collections.Counter)
 for state,multiplicity in states[n].items():
  parts=re.split(r'\b(R\d+(?:_[wl])?|fp-\d+)=',state)
  for i in range(1,len(parts),2):fields[parts[i]][parts[i+1].strip()]+=multiplicity
 return {k:{'distinct_values':len(v),'most_common':v.most_common(8)} for k,v in fields.items() if len(v)>1}
def site(n,count):
 return dict(loc(n),visits=count,instruction=instructions.get(n),tail_state_records=sum(states[n].values()),tail_unique_states=len(states[n]),tail_state_differences=differences(n),tail_state_samples=states[n].most_common(3))
report={'request':rec['key'],'source_commit':rec['source_commit'],'verify_commit':rec['verify_commit'],'B_sha256':mapping['B_sha256'],'ordinary_verdict':rec['status'],'identity':ident,'full_run_coverage_validated':coverage,'total_visits':c['total'],'distinct_instructions':len(counts),'instruction_slots':mapping['total_slots'],'terminal_B':88054,'terminal_location':loc(88054),'state_scope':'Incoming states cover the retained rotating diagnostic log only. An absent state record is not evidence of zero visits.','tail_incoming_state_records':records,'top_regions':[]}
for k,v in top:
 report['top_regions'].append(dict(section=k[0],P=k[1],native=k[2],visits=v,sites=[site(n,count) for n,count in sorted(sites[k],key=lambda x:-x[1])[:3]]))
report['terminal_sites']=[site(n,counts[n]) for n in sorted(selected) if loc(n).get('P')==terminal_pc]
report['source_groups']=[dict(section=k[0],P=k[1],native=k[2],visits=v) for k,v in grouped.most_common()]
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
with gzip.open(R/'complete-instruction-counts.json.gz','wt') as f:json.dump({'source_commit':rec['source_commit'],'request':rec['key'],'total':c['total'],'sequence':{k:c[k] for k in ['first_sequence','last_sequence','sequence_gaps']},'counts':{str(n):counts[n] for n in range(mapping['total_slots'])}},f)
print('coverage',coverage,'visits',c['total'],'incoming tail records',records)
for g in report['top_regions']:print(g['P'],g['visits'],[(s['B'],s['visits'],s['tail_unique_states']) for s in g['sites']])
