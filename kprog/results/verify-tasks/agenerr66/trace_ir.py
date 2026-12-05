from pathlib import Path
import re,json,subprocess,os
base=Path('/var/tmp/kprog-tmp/agenerr66')
p=next((base/'gen').glob('*/cache/.build-*/generated/trusted_arm64.bpf.unoptimized.bc')) if not (base/'intermediates').exists() else base/'intermediates/trusted_arm64.bpf.unoptimized.bc'
f=base/'unoptimized.ll'
subprocess.run(['llvm-dis-18',str(p),'-o',str(f)],check=True,stdin=subprocess.DEVNULL)
ids=set();text=f.read_text();lines=text.splitlines()
for l in lines:
 m=re.match(r'!(\d+) = !DILocation\(line: 48887,',l)
 if m:ids.add(m[1])
out=[l for l in lines if (m:=re.search(r'!dbg !(\d+)',l)) and m[1] in ids]
(base/'native-3c78-unoptimized.json').write_text(json.dumps({'debug_ids':sorted(ids),'instructions':out},indent=2)+'\n')
print('location IDs',len(ids),'instructions',len(out),'asm',sum('asm sideeffect' in l for l in out),flush=True)
