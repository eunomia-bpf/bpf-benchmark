from pathlib import Path
import subprocess,re,json,collections
R=Path('/workspaces/kprog-raw/aframe197');S=Path('/var/tmp/kprog-tmp/aframe197/build');b=next(S.glob('*/cache/.build-*/generated/*.unoptimized.bc'));src=b.with_name('trusted_arm64.bpf.c');lines=src.read_text().splitlines()
start=next(i+1 for i,l in enumerate(lines) if l.strip()=='arm64_l_3844:');end=next(i+1 for i,l in enumerate(lines[start:],start) if l.strip()=='arm64_l_3864:')
proc=subprocess.Popen(['llvm-dis-18',str(b),'-o','-'],stdout=subprocess.PIPE,text=True,stdin=subprocess.DEVNULL);allocas=0;variables=[];files={};byfn=collections.Counter();fn=''
for l in proc.stdout:
 if l.startswith('define '):fn=re.search(r'@([^ (]+)',l)[1]
 if ' = alloca ' in l:allocas+=1;byfn[fn]+=1
 if '= !DIFile(' in l:
  m=re.search(r'^!(\d+) = !DIFile\(filename: "([^"]+)"',l)
  if m:files[m[1]]=m[2]
 if '= !DILocalVariable(' in l:
  m=re.search(r'name: "([^"]+)".*file: !(\d+), line: (\d+)',l)
  if m:variables.append((m[1],m[2],int(m[3])))
assert proc.wait()==0
v=collections.Counter(n for n,f,l in variables if files.get(f,'').endswith('trusted_arm64.bpf.c') and start<=l<end)
out=dict(request='post-HZ4h1r',source_commit='866b1c92ca',unoptimized_bc_bytes=b.stat().st_size,total_allocas=allocas,allocas_by_function=dict(byfn),copy_source_lines=[start,end-1],copy_local_variables=sum(v.values()),copy_variable_names=v.most_common(25))
(R/'module-allocas.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
