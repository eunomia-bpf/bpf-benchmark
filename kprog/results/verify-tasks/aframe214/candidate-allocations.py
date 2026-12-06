from pathlib import Path
import subprocess,re,collections,json,time,resource
raw=Path('/workspaces/kprog-raw/aframe214');tmp=Path('/var/tmp/kprog-tmp/aframe214')
instruction_sites={};ordinal=0;start=time.monotonic();entry=False;allocas={};refs={};variables={};ops=collections.Counter();types=collections.Counter()
with (raw/'candidate-allocations.log').open('w') as log:
 p=subprocess.Popen(['llvm-dis-18',str(tmp/'candidate.bc'),'-o','-'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=log,text=True)
 for l in p.stdout:
  if l.startswith('define '):entry='@trusted_arm64_arm64_sim_xdp(' in l
  elif l.startswith('}'):entry=False
  if entry:
   m=re.match(r'  %([^ ]+) = alloca ([^,]+)',l)
   if m:allocas[m[1]]=m[2];types[m[2]]+=1;instruction_sites[m[1]]=(ordinal+1,l.strip())
   if '@llvm.dbg.declare' in l:
    m=re.search(r'metadata ptr %([^,]+), metadata !(\d+)',l)
    if m:refs[m[1]]=int(m[2])
   m=re.match(r'  (?:%[^=]+ = )?([a-z]+)',l)
   if m:ops[m[1]]+=1;ordinal+=1
  if '!DILocalVariable(' in l:
   m=re.match(r'!(\d+) = .*name: "([^"]*)".*line: (\d+)',l)
   if m:variables[int(m[1])]=(m[2],int(m[3]))
 rc=p.wait()
names=collections.Counter();origins=collections.Counter();unnamed=collections.Counter()
for a,t in allocas.items():
 v=variables.get(refs.get(a))
 if v:names[v[0]]+=1;origins[v]+=1
 else:unnamed[t]+=1
out=dict(returncode=rc,seconds=time.monotonic()-start,peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,allocations=len(allocas),instruction_count=sum(ops.values()),types=dict(types),unattributed_types=dict(unnamed),origins=[dict(name=n,line=l,count=c) for (n,l),c in origins.most_common()],names=dict(names.most_common()))
first={}
for a,t in allocas.items():
 v=variables.get(refs.get(a))
 if v and v[0] not in first:first[v[0]]=dict(ordinal=instruction_sites[a][0],instruction=instruction_sites[a][1],source_line=v[1])
out['first_instruction']=first
(raw/'candidate-allocations.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['returncode','allocations','unattributed_types']})+'\n'+json.dumps(dict(names.most_common(15))))
