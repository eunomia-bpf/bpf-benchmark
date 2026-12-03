from pathlib import Path
import os,re,json,csv,time,collections
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus2/acensus23');TASK=ROOT/'kprog/results/verify-tasks'
before=list(csv.DictReader((ROOT/'kprog/results/verify-census-arm64/20261203T193154Z/verdicts.tsv').open(),delimiter='\t'));keys={r['key'] for r in before};posts={r['post']:r['key'] for r in before};receipts={};roots=set();tables=[]
for p in TASK.glob('*/README.md'):
 t=p.read_text(errors='replace');ps=set(re.findall(r'post-[A-Za-z0-9]+',t))&posts.keys()
 if not ps:continue
 receipts[p.parent.name]={'path':str(p),'posts':sorted(ps),'mtime':p.stat().st_mtime}
 for x in re.findall(r'/workspaces/kprog-raw/([A-Za-z0-9_-]+)',t):
  if x not in ['acensus2','worktrees-saved']:roots.add(Path('/workspaces/kprog-raw')/x)
 q=Path('/workspaces/kprog-raw')/p.parent.name
 if q.is_dir():roots.add(q)
 for tab in p.parent.glob('*.tsv'):
  try:
   for row in csv.DictReader(tab.open(),delimiter='\t'):
    post=row.get('post') or row.get('request') or row.get('req')
    if post not in posts:continue
    status=row.get('after') or row.get('status') or row.get('verdict')
    if status not in ['accepted','refused']:continue
    log=row.get('log') or row.get('result_log') or row.get('after_log') or ''
    tables.append(dict(task=p.parent.name,post=post,status=status,log=log,row=row))
  except (UnicodeDecodeError,csv.Error):pass
G=collections.defaultdict(list);V=collections.defaultdict(list);n=0
for root in sorted(roots):
 if not root.is_dir():continue
 for base,dirs,files in os.walk(root):
  rel=Path(base).relative_to(root);dirs[:]=[d for d in dirs if d not in ['cache','src','source','build','.git','ws','tmp','scratch','inner','root','cache-new'] and not d.startswith(('.build','build-')) and len(rel.parts)<5]
  for name in files:
   if not name.endswith('.json') or not (name=='gen.json' or 'post-' in name):continue
   p=Path(base)/name
   if p.stat().st_size>150000:continue
   try:d=json.loads(p.read_text())
   except (ValueError,OSError):continue
   if not isinstance(d,dict):continue
   if name=='gen.json' and d.get('post') in posts and d.get('run','')+'-'+d['post'] in keys:
    obj=p.parent/'trusted_arm64.bpf.o'
    if obj.exists() or Path(str(obj)+'.zst').exists():G[posts[d['post']]].append(dict(path=str(obj),generation=d,mtime=p.stat().st_mtime))
   elif d.get('status') in ['accepted','refused'] and d.get('key') in keys:
    log=p.with_suffix('.log.gz')
    if not log.exists():log=p.with_suffix('.log')
    if log.exists():V[d['key']].append(dict(log=str(log),status=d['status'],mtime=p.stat().st_mtime,result=str(p)))
(R/'catalog.json').write_text(json.dumps(dict(before=before,generations=G,verdicts=V,tables=tables,receipts=receipts),indent=2)+'\n')
print('roots',len(roots),'generation records',sum(map(len,G.values())),'verdict records',sum(map(len,V.values())),'task tables',len(tables),'receipt tasks',len(receipts))
for post in ['post-PifVKb','post-MK9IhI','post-NseALb']:
 k=posts[post];print(post,'generations',len(G[k]),'verdicts',V[k][-3:]);print('tables',[t for t in tables if t['post']==post][-3:])
