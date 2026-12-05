from pathlib import Path
import collections,re,gzip,tarfile,json,struct,subprocess,sys,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr60');out=R/'diagnostic61';out.mkdir(exist_ok=True)
with tarfile.open(R/'agenerr61-recovered-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
identity=json.loads((out/'identity.json').read_text());expected=json.loads((R/'input-identity.json').read_text());assert identity['input_identity']==expected;assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265';assert identity['verify_b_sha256']==hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
with open(json.loads((R/'baseline.json').read_text())['B'],'rb') as f:base=ELFFile(f).get_section_by_name('kprobe/trusted').data_size//8
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');verdict=[]
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
  if 'processed ' in line or 'too large' in line or 'too many' in line:verdict.append(line.strip()[:600])
top=list(dict(counts.most_common(12)+collections.Counter({n:c for n,c in counts.items() if n<base}).most_common(12)+[(27418,counts[27418])]).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');values={n:collections.defaultdict(collections.Counter) for n,c in top}
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<200:seen[n].add(state);samples[n].append(state)
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):
   v=state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
   if v in values[n][m[1]] or len(values[n][m[1]])<512:values[n][m[1]][v]+=1
report={'diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'main_instruction_count':base,'verdict_lines':verdict[-6:],'top':[]}
for n,c in top:report['top'].append({'B':n,'visits':c,'instruction':inst.get(n),'sample_states':samples[n],'differing':{k:dict(v) for k,v in values[n].items() if len(v)>1}})
(R/'histogram61.json').write_text(json.dumps(report,indent=2)+'\n');subprocess.run([sys.executable,str(R/'map_b61.py'),*map(str,[n for n,c in top])],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
summary={'diagnostic_only':True,'captured_instruction_visits':report['captured_instruction_visits'],'distinct_instructions':report['distinct_instructions'],'top':[{'B':r['B'],'visits':r['visits'],'differing_fields':{k:len(v) for k,v in r['differing'].items()}} for r in report['top']],'source_map':json.loads((R/'source-map61.json').read_text()),'verdict_lines':report['verdict_lines']}
(R/'analysis-summary61.json').write_text(json.dumps(summary,indent=2)+'\n');(R/'analysis61.done').write_text('complete\n')
print('captured visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions']);print('top main',[(n,c) for n,c in top if n<base][:5]);print('B27418 visits',counts[27418])
