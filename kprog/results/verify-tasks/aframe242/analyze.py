from pathlib import Path
import json,tarfile,hashlib,collections,gzip,subprocess
R=Path('/workspaces/kprog-raw/aframe242');D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'aframe242-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and Path(m.name).name==m.name
  (D/m.name).write_bytes(t.extractfile(m).read())
identity=json.loads((D/'identity.json').read_text())
info=json.loads(Path('/workspaces/kprog-raw/aframe237/btf-mapping.json').read_text())
assert hashlib.sha256(Path(info['B']).read_bytes()).hexdigest()==identity['B_sha256']
assert identity['source_commit']==info['source_commit']
c=json.loads((D/'counters.json').read_text()) if (D/'counters.json').exists() else {}
counts={int(k):v for k,v in c.get('counts',{}).items()};mapping=info['mapping'];groups=collections.Counter();sites=collections.defaultdict(list)
for b,n in counts.items():
 m=mapping.get(str(b),{'file':'unmapped','line':0,'text':''});k=(m['file'],m['line'],m['text']);groups[k]+=n;sites[k].append((b,n))
valid=identity.get('coverage_ok',False) and sum(counts.values())==c.get('total') and all(str(b) in mapping for b in counts)
report={'identity':identity,'full_run_coverage_validated':valid,'counted_visits':sum(counts.values()),'distinct':len(counts),'instruction_slots':len(mapping),'zero_visit_slots':len(mapping)-len(counts),'sequence':{k:c.get(k) for k in ['sequence_gaps','first_sequence','last_sequence']},'terminal_limit_entry':28937,'terminal_mapping':mapping['28937'],'top':[dict(B=b,visits=n,mapping=mapping.get(str(b))) for b,n in sorted(counts.items(),key=lambda x:-x[1])[:24]],'source_groups':[dict(file=k[0],line=k[1],text=k[2],visits=n,sites=sorted(sites[k],key=lambda x:-x[1])[:12]) for k,n in groups.most_common(32)]}
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
with gzip.open(R/'instruction-counts.json.gz','wt') as f:json.dump({str(b):counts.get(b,0) for b in range(len(mapping))},f)
logs=list(D.glob('*.log.gz'))
with (R/'vlog.txt').open('w') as f:
 if logs:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*[str(p) for p in logs]],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
print('complete counters',valid,'visits',sum(counts.values()),'distinct',len(counts))
for g in report['source_groups'][:5]:print('line',g['line'],'visits',g['visits'],'sites',g['sites'][:3])
