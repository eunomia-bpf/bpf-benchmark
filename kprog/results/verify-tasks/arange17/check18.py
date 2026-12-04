from pathlib import Path
from types import SimpleNamespace as N
import sys,subprocess
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-arange17/kprog')
from verifier_shaping import append_bounded_copy
class ISA:
 parse_imm=staticmethod(lambda s:int(s.removeprefix('#'),0))
 reg_const=staticmethod(lambda s:'R'+s[1:] if s not in ['xzr','wzr'] else 'ZERO')
 split_operands=staticmethod(lambda s:s.split(', '))
 branch_target=staticmethod(lambda s:int(s,0))
 label=staticmethod(lambda a:'L'+str(a))
isa=ISA()
ops=[('mov',('x9','xzr')),('cmp',('x9','#4095')),('b.eq',('1000',)),('add',('x0','x9','#1')),('ldrb',('w10','[x2, x9]')),('tst',('w10','#255')),('strb',('w10','[x8, x9]')),('mov',('x9','x0')),('b.ne',('4',)),('nop',())]
ins=[N(addr=i*4,mnemonic=m,operands=o) for i,(m,o) in enumerate(ops)]
lines=[];assert append_bounded_copy(lines,1,set(),isa=isa,insns=ins,incoming={},headlen_incoming={4:{32}},all_addrs={i.addr for i in ins})
text='\n'.join(lines); scalar=text.split('#endif',1)[0];scalar='\n'.join(scalar.splitlines()[1:]);assert 'arm64_sim_bpf_copy_scalar8' in scalar
header=Path('/var/tmp/kprog-worktrees/kprog-arange17/kprog/formal/c/VerifierLoopShaping.h').read_text(); helper=header[header.index('struct arm64_sim_bpf_byte_span'):header.index('#define ARM64_SIM_L_COPY_SCALAR8_INTO')];helper=helper[helper.index('struct arm64_sim_bpf_byte_span'):helper.index('/* The caller')]+helper[helper.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8'):]
c=r'''
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define __u8 uint8_t
#define __u32 uint32_t
#define __u64 uint64_t
#define __always_inline inline __attribute__((always_inline))
#define bpf_for(i,a,b) for((i)=(a);(i)<(b);++(i))
static unsigned fault, pos;
#define ARM64_SIM_L_UNSPECIFIED() (pos++==fault)
#define bpf_probe_read_kernel(dst,size,src) memcpy(dst,src,size)
'''+helper+r'''
static __u64 r[11]; static int flags, source_tag;
#define ARM64_SIM_TAG_ABI 2
#define ARM64_SIM_ABI_KIND_RAW 0
#define __a64_sim_abi_kind 0
#define R0 0
#define R2 2
#define R8 8
#define R9 9
#define R10 10
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_MAP_VALUE 1
#define ARM64_SIM_L_REG_TAG(reg) ((reg)==R2 ? source_tag:1)
#define ARM64_SIM_L_READ_REG_PTR(reg) ((void *)(uintptr_t)r[reg])
#define ARM64_SIM_L_READ_REG_RAW(reg) r[reg]
#define ARM64_SIM_L_WRITE_REG_WIDTH(reg,val,width) (r[reg]=(val))
#define ARM64_WIDTH_64 64
#define ARM64_WIDTH_32 32
#define ARM64_SIM_RUN_KNOWN_OP3(...) (flags=1)
#define ARM64_SIM_L_SET_SUB_FLAGS(...) (flags=2)
static int candidate(void) {
'''+scalar+r'''
return -1;
L36: return 1;
L1000: return 2;
}
int main(void) {
 static unsigned char src[4095], dst[4100]; unsigned cases=0;
 fault=0;pos=0; arm64_sim_bpf_copy_scalar8((void *)dst,0,1,1); if(pos!=0||dst[0]) return 3;
 fault=0;pos=0; arm64_sim_bpf_copy_scalar8((void *)dst,0,1,0); if(pos!=1||dst[0]) return 4;

 for(source_tag=0;source_tag<=2;source_tag+=2) for (unsigned zero=0;zero<=4095;++zero) for(unsigned mode=0;mode<3;++mode) {
  memset(src,123,sizeof(src)); if(zero<4095)src[zero]=0;
  fault=mode==0?5000:mode==1?zero:zero/2;pos=0;
  memset(dst,77,sizeof(dst));r[R2]=(uintptr_t)src;r[R8]=(uintptr_t)dst;
  r[R0]=r[R9]=r[R10]=999; flags=0; int exit=candidate();
  unsigned count=0;unsigned char byte=0;
  while(count<4095) {byte=count==fault?0:src[count];++count;if(!byte)break;}
  if(r[R9]!=count||r[R0]!=count||r[R10]!=byte||exit!=(byte?2:1)||flags!=(byte?2:1))return 1;
  for(unsigned j=0;j<4100;++j)if(dst[j]!=(j<count?(j==fault?0:src[j]):77))return 2;
  ++cases;
 }
 printf("copy differential: %u cases passed; count, byte, exit, flag path, destination extent checked\n",cases);
}
'''
R=Path('/workspaces/kprog-raw/arange14');(R/'copy18.c').write_text(c)
subprocess.run(['clang-18','-O2','-Wno-macro-redefined','-Wno-unknown-attributes',str(R/'copy18.c'),'-o','/var/tmp/kprog-tmp/arange14/copy18'],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['/var/tmp/kprog-tmp/arange14/copy18'],check=True,stdin=subprocess.DEVNULL)
