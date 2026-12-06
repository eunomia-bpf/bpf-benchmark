from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/aframe148'); W=Path('/var/tmp/kprog-worktrees/kprog-aframe148'); S=Path('/var/tmp/kprog-tmp/aframe148');
s=(W/'kprog/verifier_range_shaping.h').read_text();a=s.index('#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY)');b=s.index('/* Architectural bytes',a);macros=s[a:b]
prefix='''#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 512U
#define KPROG_ARM64_STACK_TAG_SLOTS(C) ((C)/8U)
'''
# The BPF-only arithmetic asm is represented by its two exact unsigned operations
# for this native execution fixture. Empty tied-register asm executes unchanged.
native=macros.replace('asm volatile("%0 >>= 63\\n\\t%0 += -1" : "+r"(__to));','__to >>= 63; __to += (__u64)-1;')
body='''
int main(void) {
 uint64_t count=0, rng=1234567;
 for (uint64_t at=0;at<160;++at) for(unsigned tag=0;tag<16;++tag) for(unsigned sample=0;sample<32;++sample) {
   __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(512)] __attribute__((aligned(8)));
   __u64 expected[5];
   for(unsigned w=0;w<5;++w) { rng^=rng<<13; rng^=rng>>7; rng^=rng<<17; expected[w]=rng; ((uint64_t*)__a64_stack_tag)[w]=rng; }
   unsigned w=at==24?0:1+(at>>4); unsigned shift=at==24?0:(at&15)*4;
   if(w<5)expected[w]=(expected[w]&~(15ULL<<shift))|((uint64_t)tag<<shift);
   ARM64_SIM_L_TAG_SET(at,tag);
   for(unsigned k=0;k<5;++k)if(((uint64_t*)__a64_stack_tag)[k]!=expected[k])return 1;
   ++count;
 }
 printf("%llu\\n",(unsigned long long)count);
}
'''
(S/'tags.c').write_text(prefix+native+body)
p=subprocess.run(['cc','-O2','-Wno-unknown-pragmas',str(S/'tags.c'),'-o',str(S/'tags')],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'test-build.log').write_text(p.stdout+p.stderr);p.check_returncode()
p=subprocess.run([str(S/'tags')],capture_output=True,text=True,stdin=subprocess.DEVNULL);p.check_returncode()
report={'actual_macro_native_executions':int(p.stdout),'indexes':[0,159],'tag_values':[0,15],'random_word_patterns_per_pair':32,'reference_equal':True,'bpf_arithmetic_asm':'exact unsigned shift then subtract; native fixture uses those operations'}
(R/'tag-test.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
