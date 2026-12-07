from pathlib import Path
import re,json,time
r=Path('/workspaces/kprog-raw/atetframe336');root=Path('/var/tmp/kprog-tmp/atetframe336/gen')
seen={}
while not (r/'generate.rc').exists():
 for source in root.glob('*/cache/.build-*/generated/trusted_arm64.bpf.c'):
  try:
   stamp=source.stat().st_mtime_ns
   if seen.get(str(source))==stamp:continue
   text=source.read_text()
   labels=[dict(line=i+1,P='0x'+m[1]) for i,line in enumerate(text.splitlines()) if (m:=re.search(r'(?:arm64_l_|native P0x)([0-9a-f]+)(?::| )',line))]
   (r/'source-pc-map.json').write_text(json.dumps(dict(source_file=str(source),labels=labels))+'\n')
   seen[str(source)]=stamp
  except FileNotFoundError:pass
 time.sleep(3)
