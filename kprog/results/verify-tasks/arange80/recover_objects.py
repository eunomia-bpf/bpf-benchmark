import urllib.request,subprocess,io,json,hashlib,zlib
from pathlib import Path
raw=Path('/workspaces/kprog-raw/arange79');git=Path('/workspaces/repository/.git')
def pkt(b):return f'{len(b)+4:04x}'.encode()+b
want=b'fa9e8f633c6f4a79affb64f37841e1ab9f4fe735';have=b'44bdc203bc313958d6311774284491be07ac62e9'
data=pkt(b'want '+want+b' multi_ack_detailed side-band-64k ofs-delta\n')+b'0000'+pkt(b'have '+have+b'\n')+pkt(b'done\n')
req=urllib.request.Request('https://github.com/eunomia-bpf/bpf-benchmark.git/git-upload-pack',data=data,headers={'Content-Type':'application/x-git-upload-pack-request','Accept':'application/x-git-upload-pack-result'})
b=urllib.request.urlopen(req,timeout=60).read();(raw/'recovery-response.bin').write_bytes(b)
i=0;pack=bytearray();messages=[]
while i<len(b):
 n=int(b[i:i+4],16);i+=4
 if n==0:continue
 v=b[i:i+n-4];i+=n-4
 if v[:1]==b'\x01':pack.extend(v[1:])
 else:messages.append(v.decode(errors='replace'))
assert pack[:4]==b'PACK',(messages,b[:100])
p=raw/'recovery.pack';p.write_bytes(pack)
r=subprocess.run(['git','index-pack','--stdin','--fix-thin'],input=pack,cwd='/workspaces/repository',capture_output=True)
(raw/'index-pack.log').write_bytes(r.stdout+r.stderr)
print(json.dumps({'pack_bytes':len(pack),'index_pack_status':r.returncode,'result':r.stdout.decode().strip(),'stderr':r.stderr.decode()[:1000]}))
if r.returncode==0:
 import shutil
 backup=raw/'empty-objects';backup.mkdir(exist_ok=True)
 for d in (git/'objects').iterdir():
  if d.is_dir() and len(d.name)==2:
   for f in d.iterdir():
    if f.is_file() and f.stat().st_size==0:
     target=backup/(d.name+f.name)
     if not target.exists():shutil.copyfile(f,target)
     f.unlink()
 print('Empty loose placeholders preserved in',backup)
