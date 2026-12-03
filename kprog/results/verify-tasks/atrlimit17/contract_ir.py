import sys,subprocess,importlib.util,resource,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-atrlimit17')
sys.path.insert(0,str(w/'kprog'))
spec=importlib.util.spec_from_file_location('contract_specializer',w/'kprog/arm64/trusted_specializer.py')
s=importlib.util.module_from_spec(spec);sys.modules[spec.name]=s;spec.loader.exec_module(s)
out=Path('/var/tmp/kprog-tmp/atrlimit17')
for post in ['BYpc61']:
 source=out/('post-'+post+'.bpf.c')
 text=source.read_text()
 old='        ARM64_SIM_L_COPY_SCALAR8_INTO(__a64_copy_handled, __a64_copy_result, ARM64_X10, ARM64_X9, ARM64_X8);'
 insert='''        {
            __u8 st, dt;
            ARM64_SIM_L_REG_TAG_INTO(st, ARM64_X9);
            ARM64_SIM_L_REG_TAG_INTO(dt, ARM64_X8);
            __u64 bound = ARM64_SIM_L_READ_REG(ARM64_X10);
            asm volatile("copy_contract_5018" : : "r"(bound), "r"(st), "r"(dt), "r"(__builtin_constant_p(bound <= 4095ULL)), "r"(__builtin_constant_p(st == ARM64_SIM_TAG_SCALAR)), "r"(__builtin_constant_p(dt == ARM64_SIM_TAG_MAP_VALUE)));
        }
'''
 assert text.count(old)==1,text.count(old)
 source=out/('post-'+post+'-contract.c');source.write_text(text.replace(old,insert+old))
 print('compile',post,flush=True)
 p=subprocess.run(['/usr/lib/llvm-18/bin/clang',*map(str,[x for x in s.b_flags() if x != "-g"]),'-S','-emit-llvm',str(source),'-o',str(out/('post-'+post+'-contract.ll'))],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (Path('/workspaces/kprog-raw/atrlimit17')/('post-'+post+'-contract-clang.txt')).write_text(p.stderr)
 (Path('/workspaces/kprog-raw/atrlimit17')/('post-'+post+'-compile-resource.json')).write_text(json.dumps({'returncode':p.returncode, 'child_maxrss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss})+'\n')
 print('rc',p.returncode,flush=True)
 if p.returncode:sys.exit(p.returncode)
