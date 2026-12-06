from pathlib import Path
import time,re,json
R=Path('/workspaces/kprog-raw/atetframe185');S=Path('/var/tmp/kprog-tmp/atetframe185/candidate-gen')
while not (R/'final-generate.rc').exists():
 for f in S.glob('*/cache/.build-*/generated/trusted_arm64.bpf.c'):
  try:text=f.read_text(errors='replace')
  except FileNotFoundError:continue
  anchors={str(n):m[1] for n,line in enumerate(text.splitlines(),1) if (m:=re.match(r'\s*arm64_l_([0-9a-f]+):',line))}
  if anchors:(R/'generated-line-map.json').write_text(json.dumps(dict(source=str(f),lines=len(text.splitlines()),anchors=anchors),indent=2)+'\n')
 time.sleep(1)
