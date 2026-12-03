from pathlib import Path
import json,re,csv,subprocess
R=Path('/workspaces/kprog-raw/xcensus14');M=Path('/workspaces/repository');a=json.loads((R/'retained-index.json').read_text());byv={};byo={}
for x in a:byv.setdefault(x['loader_json'],[]).append(x);byo.setdefault(x['object'],[]).append(x)
def fill(xs,u='',source='',evidence=''):
 for x in xs:
  if not x['verify_commit'] and re.fullmatch('[0-9a-f]{40}',u):x['verify_commit']=u;x['utility_evidence']=evidence
  if not x['source_commit'] and re.fullmatch('[0-9a-f]{40}',source):x['source_commit']=source;x['source_evidence']=evidence
files=subprocess.check_output(['git','-C',str(M),'ls-files','kprog/results/verify-tasks','kprog/results/verify-census-x86'],text=True).splitlines()
for fn in files:
 p=M/fn
 if not p.is_file() or p.stat().st_size>12000000:continue
 if p.suffix=='.jsonl':
  for line in p.read_text(errors='replace').splitlines():
   try:d=json.loads(line)
   except ValueError:continue
   u=next((d[k] for k in ('verification_source_commit','verification_tool_commit','verify_commit','verification_commit') if isinstance(d.get(k),str)),'')
   v=next((d[k] for k in ('loader_json','loader_record','verdict','evidence') if isinstance(d.get(k),str) and d[k].endswith('.json')),'')
   o=next((d[k] for k in ('object','B','new_B') if isinstance(d.get(k),str) and d[k].endswith('.o')),'')
   source=d.get('source_commit',d.get('generation_commit',''));fill(byv.get(v,[]),u,source,fn);fill(byo.get(o,[]),u,source,fn)
 if p.suffix=='.tsv':
  for d in csv.DictReader(p.open(),delimiter='\t'):
   v=d.get('loader_json',d.get('verdict_record',''));fill(byv.get(v,[]),d.get('verify_commit',d.get('verification_tool_commit','')),d.get('loaded_source_commit',d.get('generator_commit','')),fn)
for x in a:
 if not x['verify_commit']:
  raw=Path(x['loader_json']).parent.parent/'verify-commit.txt'
  if raw.is_file():fill([x],raw.read_text().split()[0],evidence=str(raw))
 if not x['verify_commit']:
  for rec in x['receipt'].split(';'):
   readme=M/rec/'README.md'
   if not readme.is_file():continue
   us=[]
   for line in readme.read_text().splitlines():
    if re.search('verif(?:ication|y).*?(?:tool|source|utility|commit)',line,re.I):us+=re.findall(r'\b[0-9a-f]{40}\b',line)
   if len(set(us))==1:fill([x],us[0],evidence=str(readme.relative_to(M)))
extra=R/'vindex-retained.jsonl'
if extra.exists():
 known={(x['post'],x['object'],x['loader_json']) for x in a}
 for line in extra.read_text().splitlines():
  x=json.loads(line)
  key=(x['post'],x['object'],x['loader_json'])
  if key not in known:a.append(x);known.add(key)
(R/'retained-index.json').write_text(json.dumps(a,indent=2));print('missing source',sum(not x['source_commit'] for x in a),'utility',sum(not x['verify_commit'] for x in a))
