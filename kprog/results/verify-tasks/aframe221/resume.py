import sys,os,json,subprocess,resource,time,traceback
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-aframe221'); R=Path('/workspaces/kprog-raw/aframe221'); T=Path('/var/tmp/kprog-tmp/aframe221')
os.environ['KPROG_ARM64_SYSROOT']=str(W/'.cache/qemu-arm64-root')
os.environ['KPROG_KERNEL_BTF']='/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin'
sys.path.insert(0,str(W/'kprog'));sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as a
from trusted_service import normalize
from trusted_generation import packet_bounds_compiler
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
row=Path('/workspaces/kprog-raw/aframe207/first.tsv').read_text().splitlines()[0].split('\t')
metadata=normalize(json.loads(Path(row[5]).read_text()));native=T/'request.native.o';native.write_bytes(Path(row[4]).read_bytes());name='trusted_arm64';source=T/(name+'.bpf.c');obj=T/(name+'.bpf.o');proof=T/(name+'.proof.o')
link=W/'.cache/qemu-arm64-root/usr/local/bin/native-link'
os.environ.update(QEMU_LD_PREFIX=str(W/'.cache/qemu-arm64-root'),QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu')
phase=0
def run(cmd):
 global phase
 phase+=1;cmd=list(map(str,cmd)); log=R/f'backend-{phase}.log';start=time.monotonic()
 (R/'current-phase.json').write_text(json.dumps(dict(phase=phase,command=cmd,start=time.time()))+'\n')
 with log.open('w') as f:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=f)
  _,status,usage=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(status)
 (R/f'backend-{phase}.json').write_text(json.dumps(dict(command=cmd,returncode=rc,seconds=time.monotonic()-start,peak_rss_kib=usage.ru_maxrss))+'\n')
 if rc:raise RuntimeError(f'phase {phase} exit {rc}; {log}')
try:
 run([link,'--input',native,'--symbol',row[3],'--mode','proof','--preserve-entry-abi','--output',proof])
 functions,rodata=a.gen.parse_native_linked_program(a.gen.Bench(name,row[3],'raw'),T)
 functions=a.arm64_section_map_relocations(functions,native,metadata['maps'],isa=a.gen)
 text=a.gen.render_program(name,row[3],functions,a.context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section=metadata['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in metadata['maps']])
 text=a.arm64_masked_ranges(text,functions,isa=a.gen)
 text=text.replace('#include "../arm64_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/arm64/arm64_sim_local_bpf.h')))
 source.write_text(text)
 frontend=Path('/var/tmp/kprog-tmp/aframe220/automatic-large-final.bc')
 (R/'source.json').write_text(json.dumps(dict(source_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),request=row,frontend=str(frontend),source=str(source),function_inventory=[dict(caller=2547957,helper=1191818)]))+'\n')
 layout=a.shape_program('/workspaces/repository/kprog/stock-path/bin/clang',source,frontend,obj,run,arch='arm64',flags=a.b_flags(sysroot='/workspaces/repository/.cache/qemu-arm64-root'),bounds_compiler=packet_bounds_compiler())
 (R/'backend-result.json').write_text(json.dumps(dict(status='generated',object=str(obj),layout=layout))+'\n')
except Exception as e:
 (R/'backend-result.json').write_text(json.dumps(dict(status='error',error=str(e),traceback=traceback.format_exc()))+'\n')
 traceback.print_exc();sys.exit(1)
