from pathlib import Path
import re,json,subprocess
raw=Path('/workspaces/kprog-raw/aframe202');text=(raw/'profile.log').read_text();groups=[]
for block in text.split('GROUP ')[1:]:
 m=re.match(r'(\d+) live=(\d+) total=(\d+)',block)
 if not m:continue
 frames=[]
 for line in block.splitlines()[1:]:
  if not line.startswith('FRAME '):break
  _,module,offset,symbol=line.split(' ',3)
  if symbol=='?' and module!='?':
   p=subprocess.run(['llvm-symbolizer-18','--obj='+module,offset],capture_output=True,text=True,stdin=subprocess.DEVNULL)
   symbol=p.stdout.strip().split('\n')[0] if p.returncode==0 else '?'
  frames.append(dict(module=module,offset=offset,symbol=symbol))
 groups.append(dict(id=int(m[1]),live_bytes=int(m[2]),total_bytes=int(m[3]),frames=frames))
groups.sort(key=lambda g:g['live_bytes'],reverse=True)
out={'request':'post-5VMIVk','groups':groups,'tracked_live_bytes':sum(g['live_bytes'] for g in groups),'method':'Live malloc/calloc/realloc allocations >=4096 bytes; stack grouped; snapshot on first allocation failure. Smaller allocations and direct mmap are not counted.'}
(raw/'heap-profile.json').write_text(json.dumps(out,indent=2)+'\n')
for g in groups[:10]:
 print(g['id'],round(g['live_bytes']/1024**2,1),'MiB', ' -> '.join(f['symbol'] for f in g['frames'][2:6]))
print('tracked total MiB',round(out['tracked_live_bytes']/1024**2,1))
