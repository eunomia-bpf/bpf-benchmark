from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/xcensus14')
s=(R/'index.py').read_text()
s=s.replace("add(RAW/'xcensus12/gen'/v.stem/'trusted_x86.bpf.o',v,str(R),record.get('verify_commit',''))", "add(Path(record.get('generation_dir',str(RAW/'xcensus12/gen')))/v.stem/'trusted_x86.bpf.o',v,str(R),record.get('verify_commit',''))")
(R/'index-current.py').write_text(s)
for fn in ('index-current.py','enrich.py','refresh.py'):
 subprocess.run(['python3',str(R/fn)],stdin=subprocess.DEVNULL,check=True)
