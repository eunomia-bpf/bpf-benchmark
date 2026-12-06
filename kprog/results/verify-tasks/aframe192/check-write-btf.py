from pathlib import Path
import subprocess,json,hashlib
raw=Path('/workspaces/kprog-raw/aframe192');scratch=Path('/var/tmp/kprog-tmp/aframe192')
result={}
for n in ['parent','candidate']:
 s=(scratch/(n+'-write.c')).read_text().split('static void init(void)')[0].replace('#include <stdio.h>','').replace('#include <assert.h>','')
 s=s.replace('static union ', 'extern union ').replace('static __u8 ', 'extern __u8 ').replace('static __s64 ', 'extern __s64 ').replace('static unsigned ', 'extern unsigned ')
 s=s.replace('#include <stdint.h>','typedef unsigned int uint32_t;typedef unsigned char uint8_t;')
 s+='\nvoid width(unsigned long long x){ARM64_SIM_L_WRITE_REG_WIDTH(2,x,8);}\nvoid ptr(void *x){ARM64_SIM_L_WRITE_REG_PTR_TAG(2,x,0);}\nvoid sp(unsigned long long x){ARM64_SIM_L_WRITE_REG_WIDTH(32,x,8);}\n'
 src=scratch/'focused-write.c';src.write_text(s);obj=scratch/(n+'-focused.o')
 subprocess.run(['clang-18','-target','bpf','-O2','-g','-c',str(src),'-o',str(obj)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 btf=scratch/(n+'-focused.btf');subprocess.run(['llvm-objcopy-18','--dump-section','.BTF='+str(btf),str(obj)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 dis=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],stdin=subprocess.DEVNULL).splitlines()[2:]
 assert len(dis)>20, 'focused lowering must retain observable writes'
 result[n]={'btf_sha256':hashlib.sha256(btf.read_bytes()).hexdigest(),'instructions_sha256':hashlib.sha256(b'\n'.join(dis)).hexdigest(),'btf_bytes':btf.stat().st_size}
assert result['parent']==result['candidate'],result
(raw/'write-btf.json').write_text(json.dumps(result,indent=2)+'\n');print('Focused BPF instructions and BTF contents agree.')
