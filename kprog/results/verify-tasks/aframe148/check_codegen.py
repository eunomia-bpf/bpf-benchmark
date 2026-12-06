from pathlib import Path
import subprocess,json,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe148');S=Path('/var/tmp/kprog-tmp/aframe148');W=Path('/var/tmp/kprog-worktrees/kprog-aframe148')
prefix='''typedef unsigned long long __u64; typedef unsigned int __u32; typedef unsigned char __u8; typedef __u64 arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 512U
#define KPROG_ARM64_STACK_TAG_SLOTS(C) ((C)/8U)
'''
body='''
__u64 window(__u64 index,__u64 seed) {
 __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(512)] __attribute__((aligned(8)));
 for(unsigned w=0;w<5;++w)((volatile __u64*)__a64_stack_tag)[w]=seed;
 ARM64_SIM_L_TAG_SET(48+(index&7ULL),0);
 return ((volatile __u64*)__a64_stack_tag)[4];
}
'''
report={}
for name in ['before','after']:
 s=subprocess.check_output(['git','show','5244693ff9:kprog/verifier_range_shaping.h'],cwd=W,text=True) if name=='before' else (W/'kprog/verifier_range_shaping.h').read_text()
 a=s.index('#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY)');b=s.index('/* Architectural bytes',a);p=S/(name+'.c');p.write_text(prefix+s[a:b]+body)
 q=subprocess.run(['clang-18','-target','bpf','-O2','-c',str(p),'-o',str(S/(name+'.o'))],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/(name+'-fixture-build.log')).write_text(q.stdout+q.stderr);q.check_returncode()
 with (S/(name+'.o')).open('rb') as f:code=ELFFile(f).get_section_by_name('.text').data()
 ins=[struct.unpack_from('<BBhi',code,n) for n in range(0,len(code),8)]
 report[name]={'instructions':len(ins),'stack_word_stores':sum(op==0x7b and reg&15==10 for op,reg,off,imm in ins)}
 (R/(name+'-fixture.dis')).write_text(subprocess.check_output(['llvm-objdump-18','-d',str(S/(name+'.o'))],text=True))
assert report['after']['stack_word_stores']==6,report
report['bounded_window_bytes']=64
(R/'codegen-test.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
