from pathlib import Path
import subprocess,json,re
base=Path('/var/tmp/kprog-tmp/agenerr66');out={}
for stage in ['frontend','bounds']:
 p=base/'intermediates'/('trusted_arm64.bpf.'+stage+'.bc')
 ll=base/(stage+'.ll');subprocess.run(['llvm-dis-18',str(p),'-o',str(ll)],check=True,stdin=subprocess.DEVNULL)
 lines=ll.read_text().splitlines();ids=set()
 for l in lines:
  m=re.match(r'!(\d+) = !DILocation\(line: 48887,',l)
  if m:ids.add(m[1])
 ins=[l for l in lines if (m:=re.search(r'!dbg !(\d+)',l)) and m[1] in ids]
 (base/('native-3c78-'+stage+'.json')).write_text(json.dumps({'ids':sorted(ids),'instructions':ins},indent=2)+'\n')
 out[stage]={'debug_ids':len(ids),'instructions':len(ins),'asm':sum('asm sideeffect' in l for l in ins),'arithmetic':[l for l in ins if 'asm sideeffect' in l or re.search(r' = (and|sub|trunc|zext) ',l)]}
Path('/workspaces/kprog-raw/agenerr66/ir-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out),flush=True)
