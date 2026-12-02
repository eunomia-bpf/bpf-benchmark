import sys,json,shutil,collections,concurrent.futures as cf
from pathlib import Path
V=Path('/workspaces/kprog-raw/verify-arm64-20261202')
sys.path.insert(0,str(V/'vfarm4-src/kprog/verify'))
import gen
keys=json.loads((V/'vfarm4-keys.json').read_text());groups=collections.defaultdict(list)
for l in (V/'requests.tsv').read_text().splitlines():
 r=l.split('\t')
 if r[3]:groups[keys[r[0]+'-'+r[2]]].append(r)
def one(item):
 digest,rows=item
 source=None
 for r in rows:
  d=V/'gen-head'/(r[0]+'-'+r[2])
  try:
   j=json.loads((d/'gen.json').read_text());c=json.loads((d/'cache.json').read_text())
   if j['status']=='generated' and c['key']==digest:source=d;break
  except (ValueError,FileNotFoundError):pass
 if source is None:
  r=rows[0];gen.one(r,V/'gen-head','/var/tmp/kprog-tmp/vfarm4/scratch')
  source=V/'gen-head'/(r[0]+'-'+r[2])
 sj=json.loads((source/'gen.json').read_text())
 assert json.loads((source/'cache.json').read_text())['key']==digest
 for r in rows:
  d=V/'gen-head'/(r[0]+'-'+r[2])
  if d==source:continue
  try:
   if json.loads((d/'gen.json').read_text())['status']=='generated':continue
  except (ValueError,FileNotFoundError):pass
  d.mkdir(parents=True,exist_ok=True)
  for name in ('trusted_arm64.bpf.o','artifacts.json','generation.log','cache.json'):
   if (source/name).exists():shutil.copyfile(source/name,d/name)
  if sj['status']=='generated':
   a=json.loads((d/'artifacts.json').read_text());a['simulator_object']=str(d/'trusted_arm64.bpf.o');(d/'artifacts.json').write_text(json.dumps(a))
  j=dict(sj,run=r[0],app=r[1],post=r[2],entry=r[3],reused_from=source.name,cache_key=digest)
  (d/'gen.json').write_text(json.dumps(j))
 return digest,sj['status'],len(rows)
with cf.ThreadPoolExecutor(2) as pool:
 fs=[pool.submit(one,item) for item in groups.items()]
 for n,f in enumerate(cf.as_completed(fs),1):print(n,len(groups),*f.result(),flush=True)
