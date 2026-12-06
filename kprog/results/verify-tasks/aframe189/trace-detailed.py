import subprocess,re,collections,json
p=subprocess.Popen(['llvm-dis-18','/var/tmp/kprog-tmp/aframe186/candidate-sliced.bc','-o','-'],stdout=subprocess.PIPE,text=True,stdin=subprocess.DEVNULL)
c=collections.Counter();defs={}; samples={}
for l in p.stdout:
 m=re.match(r'  (%[^ ]+) = load (?:volatile )?.*?, ptr ([%@][^, ]+)',l)
 if m:defs[m[1]]=re.sub(r'[.0-9]+$','',m[2])
 else:
  m=re.match(r'  (%[^ ]+) = ([a-z]+) (.*)',l)
  if m:defs[m[1]]=m[2]+':'+re.sub(r'%[0-9]+','%N',m[3])[:110]
 m=re.match(r'  store [^ ]+ (%[^,]+), ptr %tmp[.0-9]*,',l)
 if m:
  key=defs.get(m[1],'other');c[key]+=1;samples.setdefault(key,l.strip())
p.wait()
from pathlib import Path
out={'tmp_store_origins':c.most_common(35),'samples':samples}
Path('/workspaces/kprog-raw/aframe189/tmp-origins-detailed.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(c.most_common(12)))
