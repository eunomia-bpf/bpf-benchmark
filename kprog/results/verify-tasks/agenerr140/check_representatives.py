from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr140');R=Path('/workspaces/kprog-raw/agenerr140');D=Path('/var/tmp/kprog-tmp/agenerr140')
s=(W/'kprog/arm64/arm64_sim_local_bpf.h').read_text();a=s.index('#define ARM64_SIM_L_STACK_WRITE_OWNED(');b=s.index('\n#define ',a+10);macro=s[a:b]
old=subprocess.check_output(['git','-C',str(W),'show','8b30b64c18:kprog/arm64/arm64_sim_local_bpf.h'],stdin=subprocess.DEVNULL).decode();a=old.index('#define ARM64_SIM_L_STACK_WRITE_OWNED(');b=old.index('\n#define ',a+10);old=old[a:b].replace('ARM64_SIM_L_STACK_WRITE_OWNED(', 'OLD_WRITE(')
pre=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef uint64_t __u64; typedef uint8_t __u8;
#define ARM64_WIDTH_64 8
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 4
#define ARM64_SIM_TAG_RETURN 10
#define ARM64_SIM_STACK_SAVED_SCALAR 11
#define ARM64_SIM_L_STACK_INDEX(O) (O)
#define ARM64_SIM_L_STACK_INDEX_OPACITY(I,W) ((void)0)
#define KPROG_ARM64_APPLY_WIDTH(V,W) ((W)==8?(V):((V)&((1ULL<<((W)*8))-1)))
#define KPROG_ARM64_STACK_WRITE_TAG_ACTION(W,A) ((W)&&(A))
#define KPROG_ARM64_STACK_WORD_ALIGNED(I) (!((I)&7))
#define KPROG_ARM64_STACK_WORD_INDEX(I) ((I)>>3)
#define KPROG_ARM64_STACK_WRITE_TAG_ACTION_WRITE_WORD_AND_TAG 1
#define ARM64_SIM_L_STACK_POINTER_TAG(T) ((T)==11 || ((T)>=1&&(T)<=9&&(T)!=4))
#define ARM64_SIM_L_STACK_POINTER_SAVE(I,V) (representatives[I]=(V))
#define ARM64_SIM_L_UNMATERIALIZE_INTO(O,V,T) ((O)=(V)-4096)
#define ARM64_SIM_L_STACK_PAYLOAD_STORE(I,V) (payloads[I]=(V))
#define ARM64_SIM_L_TAG_SET(I,T) (tags[I]=(T))
#define KPROG_ARM64_STACK_WRITE_LANE_COUNT(W) (W)
#define KPROG_ARM64_BYTE_AT_INTO(O,I,V,E) ((O)=(V)>>((I)*8))
#define KPROG_ARM64_STACK_WRITE_LANE_ACTIVE(W,I) ((W)>(I))
#define ARM64_SIM_L_STACK_SCALAR32_WRITE(I,W,V) ((void)0)
union { uint64_t q[8]; uint8_t b[64]; } __a64_stack;
uint64_t representatives[8],payloads[8]; uint8_t tags[8];
'''
body=r'''
int main(void){uint64_t seed=17;for(unsigned t=0;t<=11;t++)for(unsigned width=1;width<=8;width*=2)for(unsigned at=0;at+width<=64;at++)for(unsigned trial=0;trial<32;trial++){
 seed=seed*6364136223846793005ULL+1;uint64_t value=seed;
 memset(&__a64_stack,0xa5,sizeof(__a64_stack));memset(representatives,0x5a,sizeof(representatives));memset(payloads,0x3c,sizeof(payloads));memset(tags,0,sizeof(tags));
 OLD_WRITE(at,width,value,t);uint8_t bytes[64],oldtags[8];uint64_t reps[8],payload[8];memcpy(bytes,__a64_stack.b,64);memcpy(oldtags,tags,8);memcpy(reps,representatives,64);memcpy(payload,payloads,64);
 memset(&__a64_stack,0xa5,sizeof(__a64_stack));memset(representatives,0x5a,sizeof(representatives));memset(payloads,0x3c,sizeof(payloads));memset(tags,0,sizeof(tags));
 ARM64_SIM_L_STACK_WRITE_OWNED(at,width,value,t);
 assert(!memcmp(bytes,__a64_stack.b,64));assert(!memcmp(oldtags,tags,8));assert(!memcmp(payload,payloads,64));
 for(unsigned i=0;i<8;i++){if(ARM64_SIM_L_STACK_POINTER_TAG(tags[i]))assert(reps[i]==representatives[i]);else if(width==8&&at%8==0&&i==at/8)assert(representatives[i]==0);else assert(reps[i]==representatives[i]);}
 }return 0;}
'''
(D/'check.c').write_text(pre+old+'\n'+macro+'\n'+body)
subprocess.run(['clang-18','-O2','-Werror',str(D/'check.c'),'-o',str(D/'check')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(D/'check')],check=True,stdin=subprocess.DEVNULL)
print(json.dumps(dict(status='passed',cases=12*sum(65-w for w in [1,2,4,8])*32,checks=['native bytes','all tags','payload coordinates','observable representatives','inactive full-word zero'])))
