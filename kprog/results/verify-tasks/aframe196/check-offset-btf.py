from pathlib import Path
import subprocess,hashlib,json
raw=Path('/workspaces/kprog-raw/aframe196/compact');scratch=Path('/var/tmp/kprog-tmp/aframe196/compact');results={}
for n in ['parent','candidate']:
 s=(scratch/(n+'-offset.c')).read_text().split('static void dump')[0].replace('#include <stdio.h>','').replace('static __u64 input;static unsigned calls,stage;static __u64 args;','extern __u64 input;extern unsigned calls,stage;extern __u64 args;')
 for flags in range(4):
  for index in [0,30,255]:
   s+=f'\n__s64 offset_{flags}_{index}(void){{return ARM64_SIM_L_MEM_BASE_OFF({flags<<24}U,{index}U,~0ULL);}}\n'
 s+='\n__s64 dynamic(__u64 a,__u64 i,__u64 v){return ARM64_SIM_L_MEM_BASE_OFF(a,i,v);}\n'
 src=scratch/'focused-offset.c';src.write_text(s);obj=scratch/(n+'-focused.o')
 subprocess.run(['clang-18','-target','bpf','-O2','-g','-c',str(src),'-o',str(obj)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 btf=scratch/(n+'-focused.btf');subprocess.run(['llvm-objcopy-18','--dump-section','.BTF='+str(btf),str(obj)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 dis=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],stdin=subprocess.DEVNULL).splitlines()[2:]
 results[n]={'btf_sha256':hashlib.sha256(btf.read_bytes()).hexdigest(),'instructions_sha256':hashlib.sha256(b'\n'.join(dis)).hexdigest(),'btf_bytes':btf.stat().st_size}
assert results['parent']['btf_sha256']==results['candidate']['btf_sha256'],results
(raw/'offset-btf.json').write_text(json.dumps(results,indent=2)+'\n');print('Focused BTF contents agree; instruction hashes recorded separately.')
