from pathlib import Path
import re,json,collections,hashlib,gzip,tarfile,shutil
R=Path('/workspaces/kprog-raw/aframe240');D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'aframe240-diagnostic-result.tar.gz') as t:
 for m in t:
  p=Path(m.name)
  assert not p.is_absolute() and '..' not in p.parts
  if m.isdir():(D/p).mkdir(parents=True,exist_ok=True);continue
  assert m.isfile();(D/p).parent.mkdir(parents=True,exist_ok=True)
  with (D/p).open('wb') as f:shutil.copyfileobj(t.extractfile(m),f)
identity=json.loads((D/'identity.json').read_text());info=json.loads((Path('/workspaces/kprog-raw/aframe237/btf-mapping.json')).read_text());B=Path(info['B'])
assert identity['B_sha256']==hashlib.sha256(B.read_bytes()).hexdigest()
assert identity['source_commit']==info['source_commit']
counts=collections.Counter();events={};misses={};drops={}
for name in ['dispatch','pruned','branch_pruned']:
 p=D/'counters'/(name+'-hist.txt')
 if not p.exists():continue
 text=p.read_text();one={int(i):int(c) for i,c in re.findall(r'idx:\s*(\d+)\s*\}\s*hitcount:\s*(\d+)',text)}
 counts.update(one);events[name]={'visits':sum(one.values()),'distinct':len(one)}
 d=re.findall(r'Dropped:\s*(\d+)',text);drops[name]=int(d[-1]) if d else None
p=D/'counters/kprobe-profile.txt'
if p.exists():
 for line in p.read_text().splitlines():
  parts=line.split()
  if len(parts)>=3 and 'aframe240' in parts[0]:misses[parts[0]]=int(parts[2])
complete=identity['status_ok'] and len(events)==3 and len(misses)==3 and not any(misses.values()) and all(x==0 for x in drops.values()) and sum(counts.values())==16777216
mapping=info['mapping'];groups=collections.Counter();sites=collections.defaultdict(list)
for b,c in counts.items():
 m=mapping.get(str(b),{'file':'unmapped','line':0,'text':''});k=(m['file'],m['line'],m['text']);groups[k]+=c;sites[k].append((b,c))
report={'identity':identity,'diagnostic_only':True,'indexed_verdict_unchanged':True,'full_run_coverage_validated':complete,'coverage_check':'dispatch + both pruned forms = 16777216, all three histograms, zero dropped entries and probe misses; final processing-limit entry is separate','events':events,'probe_misses':misses,'histogram_drops':drops,'counted_visits':sum(counts.values()),'distinct':len(counts),'terminal_limit_entry':28937,'terminal_mapping':mapping['28937'],'top':[dict(B=b,visits=c,mapping=mapping.get(str(b))) for b,c in counts.most_common(24)],'source_groups':[dict(file=k[0],line=k[1],text=k[2],visits=c,sites=sorted(sites[k],key=lambda p:-p[1])[:12]) for k,c in groups.most_common(32)]}
(R/'final-instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
with gzip.open(R/'instruction-counts.json.gz','wt') as f:json.dump({str(i):counts[i] for i in range(max(map(int,mapping))+1)},f)
print('full_run_coverage_validated',complete,'visits',sum(counts.values()),'distinct',len(counts))
for g in report['source_groups'][:5]:print(Path(g['file']).name,g['line'],g['visits'],g['sites'][:3])
