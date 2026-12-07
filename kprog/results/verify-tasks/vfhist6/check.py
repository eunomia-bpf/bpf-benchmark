from pathlib import Path
import subprocess,json
raw=Path('/workspaces/kprog-raw');task=raw/'vfhist6';key='x86_kvm_corpus_20261201_143829_608812-post-x5cCW4'
new=task/'gen-baseline'/key/'trusted_x86.bpf.o';records=[]
for label,old in [('baseline',raw/'vfhist4/gen-baseline'/key/'trusted_x86.bpf.o'),('candidate_022f0a75bc',raw/'vfhist4/gen'/key/'trusted_x86.bpf.o')]:
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(new)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 records.append(dict(comparison=label,exit=p.returncode,result=p.stdout.strip(),error=p.stderr[-600:]))
context=raw/'vfhist4/contexts'/f'{key}.json'
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(new),str(context)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
(task/'lookup.json').write_text(p.stdout)
records.append(dict(index_lookup_exit=p.returncode,result=p.stdout[:1000],error=p.stderr[-600:]))
(task/'comparisons.json').write_text(json.dumps(records,indent=2)+'\n')
for r in records:print(json.dumps(r)[:1500])
