from pathlib import Path
import json,time,re
R=Path('/workspaces/kprog-raw/arange166');S=Path('/var/tmp/kprog-tmp/arange166/generate');seen={};start=time.time()
while True:
 for f in S.glob('*/*/cache/.build-*/generated/*.mir'):
  stamp=(f.stat().st_size,f.stat().st_mtime_ns)
  key=str(f)
  if seen.get(key)==stamp:continue
  seen[key]=stamp
  blocks=[];current=[];reading=False
  try:
   with f.open() as inp:
    for line in inp:
     if line.startswith('name:'):
      if current:blocks.append(''.join(current))
      current=[line];reading=True
     elif line.startswith('body:'):
      if current:blocks.append(''.join(current))
      current=[];reading=False
     elif reading:current.append(line)
   if blocks:
    request=next(x for x in f.parts if x.startswith('post-'))
    out=R/'machine-headers'/request;out.mkdir(parents=True,exist_ok=True)
    (out/(f.name+'.headers')).write_text('\n---\n'.join(blocks))
  except FileNotFoundError:pass
 if (R/'generation.rc').exists():break
 time.sleep(15)
(R/'watch.done').write_text('complete\n')
