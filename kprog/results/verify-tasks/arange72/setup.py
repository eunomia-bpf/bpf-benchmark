from pathlib import Path
import socket,shutil,subprocess
R=Path('/workspaces/kprog-raw/arange72');S=Path('/workspaces/repository/kprog/results/verify-tasks')
sock=socket.socket();sock.bind(('0.0.0.0',19572));sock.close()
s=(S/'agenerr21/diagnose.py').read_text().replace('agenerr21','arange72').replace('10.42.1.18:19421','10.42.1.21:19572').replace("WS=Path('/home/yunwei37/kprog-verify/agenerr19/ws')","WS=R/'ws';WS.mkdir(exist_ok=True)")
s=s.replace("key='arm64_qemu_corpus_19700101_000002_713901-post-BYpc61'", """archive=R/'arange70-001-input.tar.gz'
archive.write_bytes(urllib.request.urlopen(BASE+archive.name).read())
with tarfile.open(archive) as t:
 for m in t:
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
manifest=json.loads((WS/'kprog-raw/arange70/arange70-001-identity.json').read_text())
for name,h in manifest['files'].items():assert hashlib.sha256((WS/name).read_bytes()).hexdigest()==h,name
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'""")
s=s.replace('kprog-raw/agenerr19/agenerr19-000.tsv','kprog-raw/arange70/arange70-001.tsv').replace('kprog-raw/agenerr19/candidate','kprog-raw/arange70/gen').replace("'-m','4G'","'-m','16G'").replace('2e91a00da0c256d7d1c9e43529d625f60cca0c08','8acba9bb2b1f10ee31338d2d7bf7767f5966e922')
s=s.replace("'log_bytes':", "'verify_guest_sha256':hashlib.sha256((WS/'repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest(),'input_archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'B_sha256':hashlib.sha256((WS/'kprog-raw/arange70/gen'/key/'trusted_arm64.bpf.o').read_bytes()).hexdigest(),'log_bytes':")
(R/'diagnose.py').write_text(s)
shutil.copyfile(S/'agenerr21/state_log.c',R/'state_log.c')
(R/'arange70-001-input.tar.gz').symlink_to('/workspaces/kprog-raw/arange70/arange70-001-input.tar.gz')
s=(S/'arange70/load-server.py').read_text().replace('arange70','arange72').replace('19470','19572')
s=s.replace("('jobs.json','load.py','schedule.done')","('diagnose.py','state_log.c')")
(R/'server.py').write_text(s)
for p in [R/'diagnose.py',R/'server.py']:compile(p.read_text(),str(p),'exec')
print('Prepared diagnostic for retained post-3JT6pR; port 19572; 16 GiB guest')
