from pathlib import Path
import json,re,subprocess,csv
R=Path('/workspaces/kprog-raw/xcensus14');M=Path('/workspaces/repository');RAW=Path('/workspaces/kprog-raw')
base=list(csv.DictReader((M/'kprog/results/verify-census-x86/20261203T1140Z/verdicts.tsv').open(),delimiter='\t'));posts={b['post'] for b in base}
items={};unresolved=[];vrefs={};orefs={};utilities={}
def exists(p):return p.is_file() or Path(str(p)+'.zst').is_file()
def js(p):
 try:return json.loads(p.read_text())
 except (OSError,ValueError):return None
def add(obj,v,receipt,utility=''):
 obj=Path(obj);v=Path(v);g=js(obj.parent/'gen.json');vr=js(v)
 if not exists(obj) or not g or not vr:return False
 if g.get('post') not in posts or g.get('status')!='generated' or vr.get('status') not in ('accepted','refused','load-error'):return False
 log=v.with_suffix('.log.gz')
 if not log.exists():
  log=v.with_suffix('.log')
  if not log.exists():
   if vr.get('retained_from') and vr['retained_from']!=str(v):
    old=Path(vr['retained_from']);oldobj=old.parent.with_name(old.parent.name.replace('verdicts','gen'))/old.stem/'trusted_x86.bpf.o'
    return add(oldobj,old,receipt,utility)
   return False
 post=g['post'];key=(str(obj),str(v));stamp=max(v.stat().st_mtime,(obj.parent/'gen.json').stat().st_mtime)
 if not utility:
  for p in [v.parent.parent/'verify-commit.txt',v.parent.parent/'verification-commit.txt',v.parent.parent/'verification-commit.txt',v.parent.parent.parent/'verify-commit.txt',v.parent.parent/'load-verify-commit.txt']:
   if p.is_file() and re.fullmatch('[0-9a-f]{40}',p.read_text().strip()):utility=p.read_text().strip();break
 if not utility:utility=utilities.get(receipt,'')
 if '/xctx8/word-verdicts/' in str(v):utility='2bd897813666ac8b475ef08c9d874681cc8c03e8'
 d=dict(post=post,key=g['run']+'-'+post,object=str(obj),gen_json=str(obj.parent/'gen.json'),loader_json=str(v),verifier_log=str(log),status=vr['status'],verify_commit=utility,receipt=receipt,mtime=stamp,source_commit=g.get('source_commit',''))
 if key in items:
  old=items[key];d['receipt']=';'.join(sorted(set(old['receipt'].split(';')+[receipt])));d['verify_commit']=utility or old['verify_commit']
 items[key]=d;return True
for b in base:
 if b['loader_json']:add(Path(b['loaded_gen_json']).parent/'trusted_x86.bpf.o',b['loader_json'],'kprog/results/verify-census-x86/20261203T1140Z',b['verify_commit'])
files=subprocess.check_output(['git','-C',str(M),'ls-files','kprog/results/verify-tasks','kprog/results/verify-census-x86'],text=True).splitlines()
files=[f for f in files if Path(f).suffix in ('.md','.tsv','.json','.jsonl','.txt')]
for fn in files:
 f=M/fn
 if not f.is_file() or f.stat().st_size>12000000:continue
 receipt='/'.join(Path(fn).parts[:4]);txt=f.read_text(errors='replace')
 if f.name in ('verify-commit.txt','verification-commit.txt') and re.fullmatch('[0-9a-f]{40}',txt.strip()):utilities[receipt]=txt.strip()
 for p in re.findall(r'/workspaces/kprog-raw/[^\s"`<>;,()]+',txt):
  p=p.rstrip('].:');path=Path(p)
  if p.endswith('.json') and path.parent.name.endswith('verdicts') or p.endswith('.json') and 'verdict' in path.parent.name:vrefs.setdefault(p,set()).add(receipt)
  if p.endswith(('trusted_x86.bpf.o','trusted_x86.bpf.o.zst')):orefs.setdefault(p.removesuffix('.zst'),set()).add(receipt)
 # Explicit object/evidence records also support a receipt-relative loader JSON.
 if f.suffix=='.jsonl':
  for line in txt.splitlines():
   try:d=json.loads(line)
   except ValueError:continue
   if d.get('B','').startswith('/workspaces/') and d.get('evidence'):
    vp=Path(d['evidence']);vp=vp if vp.is_absolute() else M/receipt/vp
    add(d['B'],vp,receipt,d.get('verification_commit',''))
for vp,receipts in vrefs.items():
 v=Path(vp)
 if not v.stem.startswith("x86_") or ("post-"+v.stem.split("-post-")[-1]) not in posts:continue
 if not v.is_file():continue
 gnames=[v.parent.name.replace('verdicts','gen'),v.parent.name.replace('verdicts','generation')]
 suffix=v.stem.split('-post-')[-1]
 for name in list(gnames):
  while name.endswith('-'+suffix):
   name=name[:-(len(suffix)+1)];gnames.append(name)
 gnames += ['gen','generation']
 candidates=[v.parent.parent/g/v.stem/'trusted_x86.bpf.o' for g in dict.fromkeys(gnames)]
 candidates += [Path(o) for o in orefs if Path(o).parent.name==v.stem and Path(o).parent.parent.parent==v.parent.parent]
 found=False
 for o in candidates:
  if exists(o):
   for rec in receipts:found=add(o,v,rec) or found
   if found:break
 if not found and '-post-' in v.stem:unresolved.append(dict(verdict=vp,receipts=sorted(receipts)))
# Preserve the already performed xcensus12 loads and every comparison they made.
for gj in (RAW/'xcensus12/gen').glob('*/gen.json'):
 v=RAW/'xcensus12/verdicts'/(gj.parent.name+'.json')
 if v.exists():add(gj.parent/'trusted_x86.bpf.o',v,'/workspaces/kprog-raw/xcensus12','2bd897813666ac8b475ef08c9d874681cc8c03e8')
for d in js(RAW/'xcensus12/retained-index.json') or []:add(d['object'],d['loader_json'],d['receipt'],d['verify_commit'])
for vd in R.glob('verdicts-*'):
 if not vd.is_dir():continue
 stamp=vd.name.removeprefix('verdicts-');record=js(R/('load-tools-'+stamp+'.json')) or {}
 for v in vd.glob('*.json'):add(Path(record.get('generation_dir',str(RAW/'xcensus12/gen')))/v.stem/'trusted_x86.bpf.o',v,str(R),record.get('verify_commit',''))
resolved_verdicts={d['loader_json'] for d in items.values()}
unresolved=[d for d in unresolved if d['verdict'] not in resolved_verdicts]
out=sorted(items.values(),key=lambda d:(d['mtime'],d['object'],d['loader_json']))
(R/'retained-index.json').write_text(json.dumps(out,indent=2));(R/'unresolved-index.json').write_text(json.dumps(unresolved,indent=2));(R/'baseline.json').write_text(json.dumps(base,indent=2))
print('pairs',len(out),'requests',len({x['post'] for x in out}),'accepted requests',len({x['post'] for x in out if x['status']=='accepted'}),'unresolved',len(unresolved),'missing utility',sum(not x['verify_commit'] for x in out))
print('unresolved',json.dumps(unresolved[:8]))
