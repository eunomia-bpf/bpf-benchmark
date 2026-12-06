"""Compare the production packed-tag layout with an independent tag array."""
import json, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
text = (ROOT / 'kprog/verifier_range_shaping.h').read_text()
start = text.index('#define ARM64_SIM_L_TAG_EXTRA_WORD')
end = text.index('/* Architectural bytes', start)
macros = text[start:end]
prelude = '''#define __always_inline inline __attribute__((always_inline))
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((__u32)(C)+7U)/8U)
#define ARM64_SIM_STACK_BYTES capacity
'''
# Only the two BPF register-identity operations need native equivalents.
host = macros.replace('asm volatile("%0 >>= 63\\n\\t%0 += -1" : "+r"(__to));', '__to=(__to>>63)-1ULL;')
host = host.replace('asm volatile("" : "+r"(__lf));', '')
# The native model varies frame capacity per invocation; BPF specializes it.
host = host.replace('arm64_sim_l_tag_set(__u8 *__a64_stack_tag, __u64 index, __u8 tag)', 'arm64_sim_l_tag_set(__u8 *__a64_stack_tag, __u64 index, __u8 tag, unsigned capacity)')
host = host.replace('arm64_sim_l_tag_set(__a64_stack_tag, (INDEX), (TAG))', 'arm64_sim_l_tag_set(__a64_stack_tag, (INDEX), (TAG), capacity)')
body = '''
static int check(unsigned capacity) {
  __u64 storage[80]; memset(storage, 0, sizeof(storage));
  __u8 reference[64]={0}; unsigned count=(capacity+7)/8;
#define __a64_stack_tag ((__u8 *)storage)
  for(unsigned n=0;n<600;n++) {
    unsigned index=(n*29U+n/7U)%count;
    unsigned tag=(n*11U+n/13U)%13U;
    ARM64_SIM_L_TAG_SET(index,tag); reference[index]=tag;
    for(unsigned k=0;k<count;k++) {
      __u8 actual; ARM64_SIM_L_TAG_GET_INTO(actual,k);
      if(actual!=reference[k]) {printf("mismatch %u %u %u\\n",capacity,n,k);return 1;}
      if(ARM64_SIM_L_TAG_WORD_NUMBER(k)*8U>=ARM64_SIM_TAG_STORAGE_BYTES(capacity)) return 2;
    }
  }
  for(unsigned k=0;k<count;k++) {
    if(k!=3 && k!=4 && k!=5 && k!=26) {
      ARM64_SIM_L_TAG_SET(k,0); reference[k]=0;
    }
  }
  for(unsigned k=0;k<count;k++) {
    __u8 actual; ARM64_SIM_L_TAG_GET_INTO(actual,k);
    if(actual!=reference[k]) return 3;
  }
  return 0;
}
int main(void) {for(unsigned c=1;c<=512;c++) if(check(c))return 1; return 0;}
'''
with tempfile.TemporaryDirectory(prefix='agenerr111-tags-') as d:
    d=Path(d); src=d/'check.c'; exe=d/'check'; src.write_text(prelude+host+body)
    subprocess.run(['clang-18','-O2','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
    # Compile the actual BPF operations as well as running the host layout model.
    bpf = '''#define __always_inline inline __attribute__((always_inline))
typedef unsigned long long __u64; typedef unsigned __u32; typedef unsigned char __u8;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((__u32)(C)+7U)/8U)
#define ARM64_SIM_STACK_BYTES 288U
'''
    bpf += macros + '''\n__u64 test(__u64 index, __u8 tag) {
__u64 words[16]={0};
#define __a64_stack_tag ((__u8 *)words)
ARM64_SIM_L_TAG_SET(index,tag); __u8 value; ARM64_SIM_L_TAG_GET_INTO(value,index); return value;
}\n'''
    src.write_text(bpf)
    subprocess.run(['clang-18','-O2','-target','bpf','-c',str(src),'-o',str(d/'check.o')],check=True)
print(json.dumps(dict(capacities=512,updates=512*600,tag_values=13,reference='independent array',bpf_compile='passed')))
