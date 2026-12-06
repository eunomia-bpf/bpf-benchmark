from pathlib import Path
import inspect,json,random,sys,textwrap
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe82/kprog')
import verifier_shaping as v
source=inspect.getsource(v.reuse_frame_storage)
a=source.index('    colors={}');b=source.index('    representatives={};mapping={}',a)
code=compile(textwrap.dedent(source[a:b]),'<coloring>','exec')
rng=random.Random(82);count=0;gains=0
for n in range(2,43):
 for case in range(32):
  neighbors=[0]*n
  for i in range(n):
   for j in range(i):
    if rng.random()<0.25:neighbors[i]|=1<<j;neighbors[j]|=1<<i
  sizes={i:rng.choice([4,8]) for i in range(n)}
  env=dict(slots=list(range(n)),sizes=sizes,neighbors=neighbors)
  exec(code,env)
  colors=env['colors'];candidate=env['candidate']
  for assignment in [colors,candidate]:
   assert all(assignment[i]!=assignment[j] for i in range(n) for j in range(i) if neighbors[i] & (1<<j))
  baseline={}
  for i in sorted(range(n),key=lambda i:(-neighbors[i].bit_count(),i)):
   unavailable={baseline[j] for j in baseline if neighbors[i] & (1<<j)}
   color=0
   while color in unavailable:color+=1
   baseline[i]=color
  old=env['storage_bytes'](baseline);new=env['storage_bytes'](colors)
  assert new<=old
  gains+=new<old;count+=1
row=dict(random_conflict_graphs=count,valid_colorings=2*count,smaller_allocations=gains,byte_increases=0)
Path('/workspaces/kprog-raw/xlsframe82/color-checks.json').write_text(json.dumps(row,indent=2)+'\n')
print(json.dumps(row))
