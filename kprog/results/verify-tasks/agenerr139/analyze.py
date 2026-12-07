from pathlib import Path
import collections,gzip,hashlib,json,subprocess,tarfile
R=Path('/workspaces/kprog-raw/agenerr139'); D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'agenerr139-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and Path(m.name).name==m.name
  (D/m.name).write_bytes(t.extractfile(m).read())
identity=json.loads((D/'identity.json').read_text())
m=json.load(gzip.open('/workspaces/kprog-raw/agenerr138/B-mapping.json.gz','rt'))
assert m['source_commit']==identity['source_commit']
assert hashlib.sha256(Path(m['B']).read_bytes()).hexdigest()==m['B_sha256']==identity['B_sha256']
c=json.loads((D/'counters.json').read_text()); counts={int(k):v for k,v in c['counts'].items()}
assert set(counts)<=set(map(int,m['mapping']))
regions=collections.Counter(); region_map={};last={}
for n,s in sorted(m['mapping'].items(),key=lambda x:int(x[0])):
 sec=s['section']
 if s.get('P'):last[sec]=s['P']
 region=last.get(sec,'unmapped:'+sec) if (s.get('P') or not s['file'].endswith('.c')) else 'unmapped:'+sec
 region_map[int(n)]=region
 regions[region]+=counts.get(int(n),0)
total=sum(counts.values()); valid=identity['coverage_ok'] and total==c['total']==16777217 and c['sequence_gaps']==0 and c['first_sequence']==0 and c['last_sequence']==16777216
rows=[]
for region,n in regions.most_common(12):
 slots=[i for i,r in region_map.items() if r==region]
 hot=sorted(slots,key=lambda i:counts.get(i,0),reverse=True)[:8]
 rows.append(dict(P=region,visits=n,share=n/total,B_min=min(slots),B_max=max(slots),hot_instructions=[dict(B=i,visits=counts.get(i,0),source=m['mapping'][str(i)]) for i in hot]))
with gzip.open(R/'instruction-counts.tsv.gz','wt') as f:
 f.write('B\twhole_run_visits\tP_region\tmapping\n')
 for n,s in sorted(m['mapping'].items(),key=lambda x:int(x[0])):
  i=int(n);f.write(f"{i}\t{counts.get(i,0)}\t{region_map[i]}\t{'direct' if s.get('P') else 'preceding-source-anchor'}\n")
report=dict(identity=identity,source_commit=m['source_commit'],B_sha256=m['B_sha256'],full_run_coverage_validated=valid,counted_visits=total,distinct_observed_instructions=len(counts),instruction_slots=len(region_map),zero_visit_slots=len(region_map)-len(counts),sequence={k:c[k] for k in ['sequence_gaps','first_sequence','last_sequence']},region_mapping='P regions inherit the preceding generated-source BTF anchor within the same B section; header mappings stay in that region; generated-source records without a source line remain unmapped.',top_regions=rows,terminal_instruction=32092,frame_bytes=392,indexed_verdict='refused')
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
logs=sorted(D.glob('*.log.gz'))
with (R/'vlog.txt').open('w') as f:
 if logs:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*[str(p) for p in logs]],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
assert valid, 'Counters did not establish complete coverage; retain evidence without using it as whole-run ranking'
print('whole-run counters:',total,'visits;',len(counts),'observed slots;',len(region_map),'total slots')
for row in rows[:3]:print(row['P'],row['visits'],f"{100*row['share']:.3f}%",'hot',[(x['B'],x['visits']) for x in row['hot_instructions'][:3]])
