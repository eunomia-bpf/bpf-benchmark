from pathlib import Path
import re,json
r=Path('/workspaces/kprog-raw/atetframe310');root=Path('/var/tmp/kprog-tmp/atetframe310/gen')
for p in root.glob('*/cache/.build-*/generated/trusted_arm64.bpf.c'):
 lines=p.read_text().splitlines()
 labels=[dict(line=i+1,P='0x'+m[1]) for i,line in enumerate(lines) if (m:=re.match(r'arm64_l_([0-9a-f]+):',line))]
 if not labels:continue
 (r/'source-pc-map.json').write_text(json.dumps(dict(source_file=str(p),labels=labels))+'\n')
 spans=[]
 for i,line in enumerate(lines):
  if '__u32 __a64_copy_counter = 0;' in line:spans.append(dict(line=i+1,body=lines[max(0,i-3):i+30]))
 (r/'copy-lowering-evidence.json').write_text(json.dumps(dict(source_file=str(p),sites=len(spans),spans=spans),indent=2)+'\n')
