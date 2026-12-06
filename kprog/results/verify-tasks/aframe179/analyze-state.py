import subprocess,re,json,collections
from pathlib import Path
counts=collections.Counter();functions={};name=None;types=collections.Counter()
p=subprocess.Popen(['llvm-dis-18','/var/tmp/kprog-tmp/aframe179/state-simplified.bc','-o','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,stdin=subprocess.DEVNULL)
for line in p.stdout:
 if line.startswith('define '):
  name=line.split('@',1)[1].split('(',1)[0];functions[name]=collections.Counter()
 elif line.startswith('}'):
  name=None
 elif name:
  m=re.match(r'  (?:[%][^=]+ = )?([a-z]+) ',line)
  if m:
   op=m[1];counts[op]+=1;functions[name][op]+=1
   if op=='alloca':types[line.split('alloca ',1)[1].split(',')[0]]+=1
rc=p.wait()
out=dict(request='post-5VMIVk',input='/var/tmp/kprog-tmp/aframe179/state-simplified.bc',llvm_dis_returncode=rc,instructions=dict(counts),alloca_types=dict(types),functions={k:dict(v) for k,v in functions.items()})
Path('/workspaces/kprog-raw/aframe179/state-instructions.json').write_text(json.dumps(out,indent=2)+'\n')
