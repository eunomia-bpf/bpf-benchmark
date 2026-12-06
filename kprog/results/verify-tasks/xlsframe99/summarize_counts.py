from pathlib import Path
import gzip,json,bisect,collections
R=Path('/workspaces/kprog-raw/xlsframe99')
D=R/'diagnostic'
with gzip.open(R/'btf-native-map.json.gz','rt') as f:rows=json.load(f)
indices=[x['BTF_B'] for x in rows]
counts={}
with gzip.open(D/'complete-counts.tsv.gz','rt') as f:
 next(f)
 for line in f:
  n,c=map(int,line.split())
  if c:counts[n]=c
sites=collections.defaultdict(list)
for n,c in counts.items():
 pos=bisect.bisect_right(indices,n)-1
 if pos>=0:sites[pos].append((n,c))
ranked=[]
for pos,items in sites.items():
 row=dict(rows[pos]);row.update(peak_visits=max(c for n,c in items),total_visits=sum(c for n,c in items),first_B=min(n for n,c in items),last_B=max(n for n,c in items));ranked.append(row)
ranked.sort(key=lambda x:(-x['peak_visits'],-x['total_visits']))
d=dict(request='post-LSEu4v',source_commit='f47f805798580cb374e8725aeba0450e66f299af',diagnostic_only=True,indexed_verdict_unchanged=True,probe='do_check+0x9e',counter_domain='All do_check loop visits while current comm is verify-b',counter_slots=1048576,total_visits=sum(counts.values()),target_reported_processed=16777217,excess_visits=sum(counts.values())-16777217,distinct_visited_B=len(counts),first_stopping_B=202006,top_instruction_counts=sorted(counts.items(),key=lambda x:-x[1])[:30],top_sites=ranked[:30],coverage='Probe counts across the full collection; additional verify-b loads share this aggregate. Per-request attribution of the excess is unresolved.')
(R/'complete-counter-summary.json').write_text(json.dumps(d,indent=2)+'\n')
(R/'complete-site-counts.json').write_text(json.dumps(ranked,indent=2)+'\n')
print('visits',d['total_visits'],'target',d['target_reported_processed'],'excess',d['excess_visits'],'distinct',len(counts))
for s in ranked[:8]:print('B',s['BTF_B'],'peak',s['peak_visits'],'total',s['total_visits'],'native',s['P'])
