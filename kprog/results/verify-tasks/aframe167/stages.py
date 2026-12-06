from pathlib import Path
import json,time,datetime,shutil
R=Path('/workspaces/kprog-raw/aframe167');S=Path('/var/tmp/kprog-tmp/aframe167/build');keys=json.loads((R/'before.json').read_text())['selected'];last={};seen={}
while not (R/'generate.rc').exists():
 for key in keys:
  base=S/key
  if not base.exists():continue
  sources=list(base.glob('cache/*/generation.log'))+list(base.glob('cache/*/generated/commands.jsonl'))+list(base.glob('generated/commands.jsonl'))
  for src in sources:
   dest=R/'stage-evidence'/key/(src.parent.name+'-'+src.name)
   dest.parent.mkdir(parents=True,exist_ok=True)
   try:
    # Snapshot on persistent storage before gen.py removes compiler intermediates.
    size=src.stat().st_size
    if last.get(str(src))!=size:shutil.copyfile(src,dest);last[str(src)]=size
   except FileNotFoundError:continue
  generated=next(iter(base.glob('cache/*/generated')),None)
  stage=sorted(p.name for p in generated.iterdir()) if generated else []
  state=dict(request=key,seconds_since_seen=round(time.monotonic()-seen.setdefault(key,time.monotonic()),1),products=stage)
  if state['products']!=last.get(key):
   with (R/'stage-history.jsonl').open('a') as f:f.write(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**state))+'\n')
   last[key]=state['products']
 time.sleep(5)
(R/'stages.done').write_text('complete\n')
