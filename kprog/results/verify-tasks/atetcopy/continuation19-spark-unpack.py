from pathlib import Path
import tarfile
D=Path('/home/yunwei37/kprog-verify/atetcopy19'); W=D/'ws'
with tarfile.open(D/'input.tar.gz') as t:
 for m in t.getmembers():
  if not (m.isfile() or m.islnk()) or m.name.startswith('/') or '..' in Path(m.name).parts: raise ValueError(m.name)
  q=W/m.name; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(t.extractfile(m).read()); q.chmod(m.mode)
print('unpacked')

