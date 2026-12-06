from pathlib import Path
import subprocess,json,hashlib
root=Path('/var/tmp/kprog-worktrees/kprog-aframe189');raw=Path('/workspaces/kprog-raw/aframe189');scratch=Path('/var/tmp/kprog-tmp/aframe189')
parent=subprocess.check_output(['git','show','HEAD^:kprog/stock-path/include/stock_native_input.h'],cwd=root,text=True,stdin=subprocess.DEVNULL);candidate=(root/'kprog/stock-path/include/stock_native_input.h').read_text()
body='\nunsigned long input(unsigned long kind) { return NATIVE_LAB_ENTRY_INPUT(kind); }\n'
results={}
for name,header in [('parent',parent),('candidate',candidate)]:
 source=scratch/'btf-input.c';source.write_text(header+body)
 obj=scratch/(name+'-btf-input.o');subprocess.run(['clang-18','-target','bpf','-D__TARGET_ARCH_arm64','-O2','-g','-c',str(source),'-o',str(obj)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
 btf=scratch/(name+'-input.btf');subprocess.run(['llvm-objcopy-18','--dump-section','.BTF='+str(btf),str(obj)],stdin=subprocess.DEVNULL,capture_output=True,check=True);dump=btf.read_bytes()
 
 text=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],stdin=subprocess.DEVNULL,text=True).splitlines()[6:]
 pp=subprocess.check_output(['clang-18','-E','-P','-D__bpf__','-D__TARGET_ARCH_x86',str(source)],stdin=subprocess.DEVNULL)
 results[name]={'btf_sha256':hashlib.sha256(dump).hexdigest(),'btf_bytes':len(dump),'bpf_instructions':text,'x86_preprocessed_sha256':hashlib.sha256(pp).hexdigest()}
assert results['parent']==results['candidate']
(raw/'entry-input-btf.json').write_text(json.dumps(results,indent=2)+'\n');print('BTF types, BPF instructions and x86 preprocessed output agree')
