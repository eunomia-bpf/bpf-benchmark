import gzip,re,json,collections,bisect,csv
from pathlib import Path
R=Path('/workspaces/kprog-raw/copyhelper156');O=Path('/workspaces/kprog-raw/copyhelper157')
counts=collections.Counter()
with gzip.open(R/'diagnostic/full-state.log.gz','rb') as f:
 for l in f:
  m=re.match(rb'^(\d+): \([0-9a-f]{2}\)',l)
  if m:counts[int(m[1])]+=1
rows={int(r['B']):int(r['visits']) for r in csv.DictReader((R/'diagnostic/visits.tsv').open(),delimiter='\t')}
records=sorted((r for r in json.loads((R/'native-btf-map.json').read_text())['B_to_P'] if 'P' in r),key=lambda r:r['B']);indices=[r['B'] for r in records]
sites=collections.Counter()
for b,c in counts.items():
 if b>=65536:
  n=bisect.bisect_right(indices,b)-1;sites[records[n]['P'] if n>=0 else 'unmapped']+=c
out=dict(log_instruction_records=sum(counts.values()),high_instruction_records=sum(c for b,c in counts.items() if b>=65536),counter_high_visits=rows[65537],low_counter_comparison=[dict(B=b,counter=rows.get(b),log=counts[b]) for b in [0,1,21938,21949,21950]],high_sites=sites.most_common(),high_B_counts={b:c for b,c in counts.items() if b>=65536})
(O/'high-index.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['high_sites','high_B_counts']}));print('top high sites',sites.most_common(12))
