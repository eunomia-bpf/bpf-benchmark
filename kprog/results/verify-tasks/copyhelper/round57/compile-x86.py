import sys,subprocess,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper57');sys.path.insert(0,str(root/'kprog'));spec=importlib.util.spec_from_file_location('xs',root/'kprog/x86/trusted_specializer.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
raw=Path('/workspaces/kprog-raw/copyhelper57');d=Path('/var/tmp/kprog-tmp/copyhelper57/3EJcuD');d.mkdir(parents=True,exist_ok=True);s=d/'trusted_x86.bpf.c';s.write_text(Path('/var/tmp/kprog-tmp/copyhelper56/3EJcuD/trusted_x86.bpf.c').read_text().replace('/var/tmp/kprog-worktrees/kprog-copyhelper56',str(root)))
def run(command):
 command=list(map(str,command));p=subprocess.run(command,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 with (raw/'x86-compile-commands.jsonl').open('a') as f:f.write(json.dumps(dict(command=command,rc=p.returncode,stdout=p.stdout,stderr=p.stderr))+'\n')
 p.check_returncode()
m.compile_simulator(str(root/'kprog/stock-path/bin/clang'),s,s.with_suffix('.bpf.o'),run)
(raw/'compile-x86.done').write_text(str(s)+'\n')
print('x86 reconstruction completed',flush=True)
