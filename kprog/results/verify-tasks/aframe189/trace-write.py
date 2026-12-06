import subprocess,re,collections,json
from pathlib import Path
p=subprocess.Popen(['llvm-dis-18','/var/tmp/kprog-tmp/aframe186/candidate-sliced.bc','-o','-'],stdout=subprocess.PIPE,text=True,stdin=subprocess.DEVNULL)
c=collections.Counter();examples={}
for l in p.stdout:
 m=re.match(r'  store i64 ([^,]+), ptr %__a64_l_reg[.0-9]*,',l)
 if m:
  value=m[1];key='constant '+value if re.fullmatch('-?[0-9]+',value) else 'dynamic';c[key]+=1;examples.setdefault(key,l.strip())
p.wait()
out={'source_commit':'5a7dcfdd95','captured_register_initializers':dict(c),'total':sum(c.values()),'source_macros':['ARM64_SIM_L_WRITE_REG_WIDTH','ARM64_SIM_L_WRITE_REG_PTR_TAG'],'header':'kprog/arm64/arm64_sim_local_bpf.h','examples':examples}
Path('/workspaces/kprog-raw/aframe189/write-capture-origins.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'total':sum(c.values()),'constants':sum(v for k,v in c.items() if k.startswith('constant')),'dynamic':c['dynamic']}))
