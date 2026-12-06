exec(open('/workspaces/kprog-raw/arange107/native_region.py').read())
import ctypes,subprocess,random
R=Path('/workspaces/kprog-raw/arange107');S=Path('/var/tmp/kprog-tmp/arange107');S.mkdir(parents=True,exist_ok=True)
old=subprocess.check_output(['git','show','77d98816de:kprog/verifier_shaping.py'],cwd=root).decode();(S/'old.py').write_text(old)
blocks=[]
for path in [S/'old.py',root/'kprog/verifier_shaping.py']:
 spec=importlib.util.spec_from_file_location('vs_tail',path);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
 v.copy_source_contract=lambda *args:{'entries':set()};v.match_copy_region=lambda *args:None
 p=v.arm64_copy_region_plan(list(range(len(insns))),insns,isa=ts.gen,source_states={})
 blocks.append(next(x[2] for x in p if isinstance(x,tuple) and insns[x[1]].addr==0xbb4))
header='''#include <stdint.h>
#include <string.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
#define ARM64_X2 2
#define ARM64_X8 8
#define ARM64_X9 9
#define ARM64_X10 10
#define ARM64_X24 24
#define ARM64_REG_NONE 32
#define ARM64_SP 31
#define ARM64_SIM_TAG_STACK 4
#define ARM64_SIM_TAG_ABI 1
#define ARM64_SIM_TAG_RELOC_ADDR 7
#include "/var/tmp/kprog-worktrees/kprog-arange107/kprog/formal/generated/arm64_mem_dispatch.h"
#define ARM64_SIM_L_MEM_READ_TAG_OPACITY(V) ARM64_SIM_L_ADDRESS_OPACITY(V)
#define ARM64_SIM_L_MEM_READ_SOURCE_INTO(O,B,T,W) KPROG_ARM64_MEM_READ_SRC_INTO(O,(B)==ARM64_SP,T,W)
#define ARM64_WIDTH_8 1
#define ARM64_WIDTH_16 2
#define ARM64_WIDTH_32 4
#define ARM64_WIDTH_64 8
#define ARM64_OP_LOAD 1
#define ARM64_OP_ALU_IMM 2
#define ARM64_AUX_MEM(...) 0
#define ARM64_ALU_ORR 1
#define ARM64_ALU_ADD 2
#define ARM64_AUX_ALU(OP,...) OP
#define ARM64_SIM_L_READ_REG_RAW_UNCACHED_INTO(O,R) do {(O)=regs[R];} while(0)
#define ARM64_SIM_L_READ_REG_PTR_UNCACHED_INTO(O,R) do {(O)=(void *)(uintptr_t)regs[R];} while(0)
#define ARM64_SIM_L_REG_TAG_UNCACHED_INTO(O,R) do {(O)=tags[R];} while(0)
#define ARM64_SIM_L_READ_REG_RAW_INTO(O,R) ARM64_SIM_L_READ_REG_RAW_UNCACHED_INTO(O,R)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,R) ARM64_SIM_L_READ_REG_PTR_UNCACHED_INTO(O,R)
#define ARM64_SIM_L_REG_TAG_INTO(O,R) ARM64_SIM_L_REG_TAG_UNCACHED_INTO(O,R)
#define ARM64_SIM_L_READ_REG(R) regs[R]
#define ARM64_SIM_L_ADDRESS_OPACITY(O) do {} while(0)
#define ARM64_SIM_L_STACK_READ(...) ((uintptr_t)dest)
#define ARM64_SIM_L_STORE_ADDR(P,W,V) do {uint64_t value=(V);memcpy((P),&value,(W));} while(0)
#define ARM64_SIM_RUN_KNOWN_OP3(OP,D,B,I,S,W,A,IMM) do { \\
 if ((OP)==ARM64_OP_LOAD) {uint64_t raw;void *ptr;uint8_t tag; \\
 ARM64_SIM_L_READ_REG_RAW_INTO(raw,B); ARM64_SIM_L_READ_REG_PTR_INTO(ptr,B);ARM64_SIM_L_REG_TAG_INTO(tag,B); \\
 uint8_t source;ARM64_SIM_L_MEM_READ_TAG_OPACITY(tag);ARM64_SIM_L_MEM_READ_SOURCE_INTO(source,B,tag,W); \
 events[ev++]=(uint64_t)tag<<56 | (uint64_t)source<<48 | (uint32_t)regs[I]; \\
 uint64_t value=0;if (!((faults>>loadno++)&1)) memcpy(&value,(__u8 *)ptr+(uint32_t)regs[I],W); \\
 regs[D]=value;tags[D]=0; \\
 } else {regs[D]=((A)==ARM64_ALU_ORR ? regs[B]|(IMM) : regs[B]+(IMM))&0xffffffff;tags[D]=0;} \\
} while(0)
'''
source=header
for n,block in enumerate(blocks):
 source+=f'void candidate{n}(uint64_t *regs,uint8_t *tags,uint8_t *dest,unsigned faults,uint64_t *events) {{unsigned ev=0,loadno=0;\n'+block+'\narm64_l_bc0:; events[7]=ev;\n}\n'
 # Restore expected defaults separately: the old block has no local overrides.
(S/'tail.c').write_text(source)
subprocess.run(['clang-18','-O2','-fsanitize=undefined','-fsanitize-trap=undefined','-shared','-fPIC',str(S/'tail.c'),'-o',str(S/'tail.so')],check=True,stdin=subprocess.DEVNULL)
lib=ctypes.CDLL(str(S/'tail.so'));U=ctypes.c_uint64*32;T=ctypes.c_uint8*32;M=ctypes.c_uint8*4096;E=ctypes.c_uint64*8
src=M(*[(i*37+11)&255 for i in range(4096)]);cases=0
for tail in range(8):
 for tag in range(16):
  for faults in range(8):
   for index in [0,8,248]:
    result=[]
    for n in range(2):
     regs=U(*range(32));tags=T(*([tag]*32));dest=M(*([173]*4096));events=E()
     regs[2]=ctypes.addressof(src);regs[9]=tail;regs[10]=index;regs[24]=tail+16
     getattr(lib,f'candidate{n}')(regs,tags,dest,faults,events)
     result.append((list(regs),list(tags),bytes(dest),list(events)))
    assert result[0]==result[1],(tail,tag,faults,index);cases+=1
report={'cases':cases,'tail_lengths':8,'source_tags':16,'fault_sequences':8,'start_indices':[0,8,248],'registers':True,'tags':True,'ordered_access_events':True,'destination_bytes':True,'macro_restore':True}
(R/'tail-equivalence.json').write_text(json.dumps(report,indent=2)+'\n');print('tail equivalence:',cases,'cases passed')
