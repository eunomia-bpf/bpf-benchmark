from pathlib import Path
import sys,subprocess,json,copy,re
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper');R=Path('/workspaces/kprog-raw/copyhelper/round5')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64/micro-prog')]
import generate_micro_sim_proofs as isa
from verifier_shaping import append_bounded_copy
text='''100: mov x9, xzr
104: cmp x9, #0xfff
108: b.eq 124 <end>
10c: ldrb w10, [x8, x9]
110: strb w10, [x22, x9]
114: add x9, x9, #0x1
118: tst w10, #0xff
11c: b.ne 104 <loop>
120: nop
124: ret'''
def emit(text,extra=None):
 insns=isa.parse_flat_instructions(chr(10).join(l.replace(': ', ': 00000000 '+chr(9),1) for l in text.splitlines()));lines=[]
 append_bounded_copy(lines,next(n for n,i in enumerate(insns) if i.addr==0x104),set(),isa=isa,insns=insns,incoming={0x104,0x124,*(extra or [])},headlen_incoming={0x104:{0x11c}},all_addrs={i.addr for i in insns})
 return lines
lines=emit(text);assert 'arm64_sim_bpf_copy_scalar8(' in '\n'.join(lines)
rejections={
 'nonzero-init':text.replace('mov x9, xzr','mov x9, #1'),
 'stride-two':text.replace('add x9, x9, #0x1','add x9, x9, #0x2'),
 'other-byte-store':text.replace('strb w10','strb w11'),
 'other-byte-test':text.replace('tst w10','tst w11'),
 'unbounded-count':text.replace('#0xfff','#0x1000'),
 'source-clobber':text.replace('[x8, x9]','[x10, x9]'),
 'destination-clobber':text.replace('[x22, x9]','[x9, x9]'),
 'different-counter':text.replace('[x8, x9]','[x8, x11]'),
}
for name,t in rejections.items():assert not emit(t),name
assert not emit(text,{0x10c})
padded=text.replace('100: mov x9, xzr','fc: mov x9, xzr'+chr(10)+'100: nop')
assert 'arm64_sim_bpf_copy_scalar8(' in chr(10).join(emit(padded))
assert not emit(padded,{0x100})
(R/'fixed-emitted.txt').write_text('\n'.join(lines)+'\n')
(R/'fixed-matcher-check.json').write_text(json.dumps(dict(accepted=1,rejected=list(rejections)+['external-entry']),indent=2)+'\n')
# Compile the actual emitted branch and exercise both native exits and flags.
pre=(R/'baseline-copy-check.c').read_text().split('static __attribute__((always_inline)) inline __u64 x86_sim_bpf_copy_bytes(')[0]
pre+='''
#define __bpf__ 1
#define ARM64_SIM_L_DEFAULT_READ_FAULT 1
#define ARM64_X8 8
#define ARM64_X9 9
#define ARM64_X10 10
#define ARM64_X22 22
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_WIDTH_32 32
#define ARM64_WIDTH_64 64
#define ARM64_OP_TST_IMM 0
#define ARM64_REG_NONE 0
#define ARM64_MOD_NONE 0
#define ARM64_AUX_ALU(A,B,C) 0
#define ARM64_SIM_L_REG_TAG(R) ((R)==22 ? 3 : 0)
#define ARM64_SIM_L_READ_REG_PTR(R) ((void *)(uintptr_t)regs[R])
#define ARM64_SIM_L_READ_REG_RAW(R) (regs[R])
#define ARM64_SIM_L_WRITE_REG_WIDTH(R,V,W) (regs[R]=(W)==32 ? (__u32)(V) : (V))
#define ARM64_SIM_RUN_KNOWN_OP3(...) (flags=(regs[10]&255) ? 0 : 4)
#define ARM64_SIM_L_SET_SUB_FLAGS(A,B,W) (flags=(A)==(B) ? 6 : (A)<(B) ? 8 : 2)
static unsigned long long regs[31];static unsigned flags;
static int represented(void *destination,void *source) {
 regs[8]=(unsigned long long)source;regs[22]=(unsigned long long)destination;regs[9]=0;
'''
body='\n'.join(lines)
zero=isa.label(0x120);end=isa.label(0x124)
post=f'\n return -1;\n{zero}:return 0;\n{end}:return 1;\n}}\n'+r'''
int main(void) {
 unsigned cases=0;
 for(unsigned overlap=0;overlap<2;overlap++)for(int fault=-1;fault<=4095;fault+=17)
 for(int zero=-1;zero<=4095;zero+=17)for(int choice=-1;choice<2;choice++) {
  unsigned char a[9000],b[9000];unsigned src=4096,dst=overlap?src+1:0;
  memset(a,65,sizeof(a));if(zero>=0)a[src+zero]=0;memcpy(b,a,sizeof(a));
  fault_start=fault;forced_failure=0;choice_at=choice;choice_pos=0;origin=(unsigned long)(a+src);
  __u64 want=reference(a+dst,a+src,4095,1);
  choice_pos=0;origin=(unsigned long)(b+src);
  int exit=represented(b+dst,b+src);
  unsigned count=want>>8,last=want&255;
  if(memcmp(a,b,sizeof(a)) || regs[9]!=count || regs[10]!=last || exit!=(last!=0) || flags!=(last?6:4))return 1;
  cases++;
 }
 printf("%u emitted-loop semantic cases passed: bytes, overlap, suffix, count, last byte, both exits and NZCV flags\n",cases);
 return 0;
}
'''
(R/'fixed-check.c').write_text(pre+body+post)
subprocess.run(['/usr/lib/llvm-18/bin/clang','-O2','-Wall','-Werror',str(R/'fixed-check.c'),'-o','/var/tmp/kprog-tmp/copyhelper5-fixed'],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper5-fixed'],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL)
(R/'fixed-check.log').write_text(p.stdout);print(p.stdout,end='')
