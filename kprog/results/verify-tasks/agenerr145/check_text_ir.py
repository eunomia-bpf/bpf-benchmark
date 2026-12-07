from pathlib import Path
import subprocess,json
s=Path('/var/tmp/kprog-tmp/agenerr145');r=Path('/workspaces/kprog-raw/agenerr145')
src=s/'snapshot-bpf.c'
for kind,mode in [('bc','-c'),('ll','-S')]:
 ir=s/('initial.'+kind); opt=s/('optimized-'+kind+'.bc'); obj=s/('emitted-'+kind+'.o')
 for cmd in [['clang-18','-target','bpf','-g','-O2','-Xclang','-disable-llvm-passes','-emit-llvm',mode,str(src),'-o',str(ir)],['opt-18','-passes=function(simplifycfg),default<O2>',str(ir),'-o',str(opt)],['clang-18','-target','bpf','-O2','-g','-c',str(opt),'-o',str(obj)]]:
  subprocess.run(cmd,stdin=subprocess.DEVNULL,check=True,capture_output=True)
from elftools.elf.elffile import ELFFile
sections={}
for kind in ('bc','ll'):
 with (s/('emitted-'+kind+'.o')).open('rb') as f:
  e=ELFFile(f);sections[kind]={n:len(e.get_section_by_name(n).data()) for n in ('.BTF','.BTF.ext')}
comparison=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(s/'emitted-bc.o'),str(s/'emitted-ll.o')],stdin=subprocess.DEVNULL,text=True).strip()
assert comparison.startswith('same'),comparison
result=dict(status='passed',comparison=comparison,sections=sections,metadata_preserved='!DICompileUnit' in (s/'initial.ll').read_text())
assert result['metadata_preserved']
(r/'text-ir-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
