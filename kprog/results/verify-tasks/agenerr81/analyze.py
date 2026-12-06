from pathlib import Path
import collections,re,gzip,tarfile,json,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr81');out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'agenerr81-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as src,(out/m.name).open('wb') as dst:
   import shutil;shutil.copyfileobj(src,dst)
p=out/'full-state.log.gz';counts=collections.Counter();blocks=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;blocks[n//16*16]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
selected=set(range(21993,22008))|{n for n,c in counts.most_common(16)}
samples={n:[] for n in selected};seen={n:set() for n in selected}
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<24:seen[n].add(state);samples[n].append(state)
rec=next(iter(json.loads(Path('/workspaces/kprog-raw/agenerr79/records.json').read_text()).values()))
mapping_data=json.loads((R/'source-mapping.json').read_text());sections=mapping_data['sections'];main=mapping_data['main'];main_length=mapping_data['main_length']

def mapping(n):
 sec='.text' if n>=main_length else main;idx=n-main_length if sec=='.text' else n;rows=sections[sec];q=bisect.bisect_right([v['B'] for v in rows],idx)-1
 if q<0:return {'B':n,'section':sec}
 return dict(rows[q],B=n,line_record_B=rows[q]['B'],section=sec)
def entry(n):return {'B':n,'visits':counts[n],'instruction':inst.get(n),'mapping':mapping(n),'sample_states':samples.get(n,[])}
report={'request':rec['request'],'source_commit':rec['source_commit'],'B_sha256':rec['B_sha256'],'diagnostic_only':True,'indexed_verdict_unchanged':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'window':[entry(n) for n in range(21993,22008)],'top':[entry(n) for n,c in counts.most_common(16)],'hottest_blocks':[{'start_B':n,'end_B':n+15,'visits':c,'mapping':mapping(n)} for n,c in blocks.most_common(12)],'source_line_check':{'matched':sum(r.get('source_line_matches',False) for rows in sections.values() for r in rows),'mismatched':sum(r.get('source_line_matches') is False for rows in sections.values() for r in rows)}}
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-counts.tsv').write_text('B\tvisits\n'+''.join(f'{n}\tcounts\n'.replace('counts',str(c)) for n,c in sorted(counts.items())))
print('captured',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for x in report['top'][:5]+report['window'][:2]:print('B',x['B'],'visits',x['visits'],'P',x['mapping'].get('P',x['mapping'].get('P_expansion')))
