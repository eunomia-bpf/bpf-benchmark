import subprocess,re,json,collections
from pathlib import Path
counts=collections.Counter();names=collections.Counter();origins=collections.Counter();n=0
p=subprocess.Popen(['llvm-dis-18','/var/tmp/kprog-tmp/aframe179/state-simplified.bc','-o','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,stdin=subprocess.DEVNULL)
for line in p.stdout:
 if ' = alloca ' in line:
  n+=1;name=line.strip().split(' = ')[0];names[re.sub(r'[.0-9]+$','',name)]+=1
 if '!DILocalVariable(' in line:
  m=re.search(r'name: "([^"]+)".*line: ([0-9]+)',line)
  if m:origins[m[1]+':'+m[2]]+=1
rc=p.wait()
o={'input':'/var/tmp/kprog-tmp/aframe179/state-simplified.bc','returncode':rc,'allocations':n,'allocation_names':names.most_common(30),'debug_variables':origins.most_common(20)}
Path('/workspaces/kprog-raw/aframe181/allocation-origins.json').write_text(json.dumps(o,indent=2)+'\n')
print(json.dumps(o))
