from pathlib import Path
import collections,gzip,json,re,hashlib
R=Path('/workspaces/kprog-raw/agenerr129')
S=Path('/workspaces/kprog-raw/agenerr128/diagnostic/full-state.log.gz')
m=json.load(gzip.open('/workspaces/kprog-raw/agenerr126/B-mapping.json.gz','rt'))
counts=collections.Counter(); pat=re.compile(r'^(\d+): \([a-f0-9]{2}\) ')
first=None; tail='';bytes_read=0
with gzip.open(S,'rt',errors='replace') as f:
 for line in f:
  if first is None: first=line[:200]
  bytes_read+=len(line.encode());tail=(tail+line)[-2000:]
  v=pat.match(line)
  if v: counts[int(v[1])]+=1
assert set(counts)<=set(map(int,m['mapping']))
regions=collections.Counter(); mapping={};last={}
for n,s in sorted(m['mapping'].items(),key=lambda x:int(x[0])):
 sec=s['section']
 if s.get('P'): last[sec]=s['P']
 region=last.get(sec,'unmapped:'+sec) if (s.get('P') or not s['file'].endswith('.c')) else 'unmapped:'+sec
 mapping[int(n)]=region
 regions[region]+=counts[int(n)]
with gzip.open(R/'instruction-counts.tsv.gz','wt') as f:
 f.write('B\tcaptured_visits\tP_region\tmapping\n')
 for n,s in sorted(m['mapping'].items(),key=lambda x:int(x[0])):
  i=int(n);f.write(f"{i}\t{counts[i]}\t{mapping[i]}\t{'direct' if s.get('P') else 'preceding-source-anchor'}\n")
total=sum(counts.values());processed=int(re.search(r'processed (\d+) insns',tail)[1]);rows=[]
for region,c in regions.most_common(3):
 slots=[n for n,r in mapping.items() if r==region]
 hot=sorted(slots,key=lambda n:counts[n],reverse=True)[:3]
 rows.append(dict(P=region,captured_visits=c,captured_share=c/total,B_min=min(slots),B_max=max(slots),hot_instructions=[dict(B=n,visits=counts[n],source=m['mapping'][str(n)]) for n in hot]))
summary=dict(source_commit=m['source_commit'],B_sha256=m['B_sha256'],diagnostic_log=str(S),diagnostic_sha256=hashlib.sha256(S.read_bytes()).hexdigest(),capture_mode='rotating-log-tail',capacity=1073741823,uncompressed_bytes=bytes_read,captured_instruction_visits=total,distinct_observed_instructions=len(counts),counter_rows=len(mapping),indexed_processed=processed,captured_to_processed_ratio=total/processed,first_log_line_fragment=first,coverage='Counters cover every B slot. Zero means absent from the retained tail; whole-run visit counts cannot be recovered from this archive.',region_mapping='P regions inherit the preceding generated-source BTF anchor within each B section; header mappings are included in that region.',top_regions_in_captured_tail=rows,terminal_instruction=32955,terminal_P='0x3540',verdict='refused',frame_bytes=376)
(R/'histogram-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('counter rows',len(mapping),'observed',len(counts),'captured',total,'processed',processed)
for x in rows:print(x['P'],x['captured_visits'],f"{100*x['captured_share']:.3f}%",'B',x['B_min'],x['B_max'])
