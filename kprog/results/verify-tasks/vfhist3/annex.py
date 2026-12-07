from pathlib import Path
import csv,json,subprocess,gzip,hashlib
R=Path('/workspaces/kprog-raw/vfhist3');D=R/'receipt';BASE=Path('/workspaces/repository/kprog/results');a=json.loads((R/'final-inventory.json').read_text());posts={x['post'] for x in a};base=list(csv.DictReader((BASE/'verify-baseline-20261202/verdicts.tsv').open(),delimiter='\t'));idx=list(csv.DictReader(Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open(),delimiter='\t'));extra=[]
for x in base:
 if 'unbounded min' not in x['error'] or x['post'] in posts:continue
 key=x['run']+'-'+x['post'];obs=[o for o in idx if o['request']==key and o['verdict']=='accepted'];assert obs
 o=max(obs,key=lambda t:t['time']);ctx=R/'contexts-retained'/f'{key}.json';ctx.write_text(o['context']);p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',o['object'],str(ctx)],stdin=subprocess.DEVNULL,capture_output=True,text=True);assert p.returncode==0;v=json.loads(p.stdout);assert v['verdict']=='accepted';v.pop('context',None);extra.append(dict(x,key=key,groups=['baseline-unbounded-annex'],status='retained-acceptance',acceptance=o,lookup=dict(exit=0,result=v,context=str(ctx))))
assert len(extra)==5 and all(x['app']=='otel' for x in extra)
(R/'baseline-annex.json').write_text(json.dumps(extra,indent=2));(D/'baseline-annex.json.gz').write_bytes(gzip.compress((R/'baseline-annex.json').read_bytes(),mtime=0))
p=D/'programs.tsv';rows=list(csv.DictReader(p.open(),delimiter='\t'));fields=list(rows[0])
for x in extra:
 o=x['acceptance'];row={f:'' for f in fields};row.update(request=x['key'],app=x['app'],entry=x['entry'],groups='baseline-unbounded-annex',status='retained-acceptance',retained_verdict='accepted',retained_B=o['object'],retained_log=o['log'],evidence='baseline-annex.json.gz');rows.append(row)
with p.open('w') as f:w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(sorted(rows,key=lambda q:(q['app'],q['request'])))
p=D/'counts.tsv';counts=list(csv.DictReader(p.open(),delimiter='\t'));fields=list(counts[0])
for x in counts:
 if x['app']=='otel':
  for n in ['named','before_accepted','after_accepted']:x[n]=str(int(x[n])+5)
with p.open('w') as f:w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(counts)
p=D/'README.md';s=p.read_text().replace('The exact union is 134 x86 requests:', 'The explicit source-list union is 134 x86 requests:').replace('with overlaps. programs.tsv','with overlaps. Five additional OTel requests from the baseline unbounded-min group form the acceptance-only annex, giving 139 covered requests. programs.tsv').replace('Before this session, 92 had retained acceptance: Tracee 73/95, Tetragon 18/38 and OTel 1/1.','Before this session, 97 had retained acceptance: Tracee 73/95, Tetragon 18/38 and OTel 6/6.').replace('all 134 returned exit 0','all 139 returned exit 0').replace('OTel 1/1 -> 1/1; total 92/134 -> 94/134','OTel 6/6 -> 6/6; total 97/139 -> 99/139');s=s.replace('indexed records are retained in inventory.json.gz.','indexed records are retained in inventory.json.gz and baseline-annex.json.gz.');p.write_text(s)
p=D/'result.md';s=p.read_text().replace('134-request','139-request').replace('OTel 1/1 -> 1/1; total 92/134 -> 94/134','OTel 6/6 -> 6/6; total 97/139 -> 99/139').replace('All 134 retained lookups','All 139 retained lookups');p.write_text(s);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/vfhist3/result.md').write_text(s)
(D/'annex.py').write_bytes(Path(__file__).read_bytes());manifest={str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.is_file() and p.name!='sha256.json'};(D/'sha256.json').write_text(json.dumps(manifest,indent=2));print('baseline annex',len(extra),'retained acceptances; total 139 covered, 97 -> 99 accepted')
