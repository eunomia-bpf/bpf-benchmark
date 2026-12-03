#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef int64_t __s64;
#define __bpf__ 1
#define ARM64_SIM_LOCAL_BPF_H 1
#define ARM64_SIM_L_READ_FAULT 1
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_WIDTH_8 1
static __u64 regs[3]; static unsigned char data[4100]; static unsigned tags[8]; static int clobbers,fast;
#define ARM64_SIM_L_READ_REG(R) regs[R]
#define ARM64_SIM_L_READ_REG_PTR(R) ((void *)(uintptr_t)regs[R])
#define ARM64_SIM_L_REG_TAG(R) ARM64_SIM_TAG_MAP_VALUE
#define bpf_for(I,A,B) for ((I)=(A); (I)<(B); ++(I))
#define KPROG_ARM64_STORE_BYTES(P,W,V) (*(volatile __u8 *)(P)=(V))
#define ARM64_SIM_L_MEMORY_TAG_TRANSFER(D,T,S,U,L,C) do { for(int q=0;q<8;q++)if(tags[q]==11)tags[q]=0; fast++; } while(0)
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobbers)
#define ARM64_SIM_LIBC_MEMSET() do { memset((void *)(uintptr_t)regs[0],regs[1],regs[2]); ARM64_SIM_L_MEMORY_TAG_TRANSFER(0,0,0,0,0,0); ARM64_SIM_L_HELPER_CLOBBERS(); } while(0)
#include "/var/tmp/kprog-worktrees/kprog-alimit2/kprog/formal/c/VerifierLoopShaping.h"
#define CHECK(N,V) do { memset(data,0x55,sizeof(data)); for(int q=0;q<8;q++)tags[q]=q%2?11:3; regs[0]=(uintptr_t)(data+2); regs[1]=(V); regs[2]=(N); clobbers=fast=0; ARM64_SIM_LIBC_MEMSET_SHAPED(); assert(clobbers==1 && fast==1); for(int q=0;q<4100;q++) assert(data[q]==(q>=2 && q<2+(N) ? (__u8)(V) : 0x55)); for(int q=0;q<8;q++)assert(tags[q]==(q%2?0:3)); } while(0)
static void dynamic(unsigned length, unsigned byte) { length &= 4095U; CHECK(length,byte); }
int main(void) { CHECK(0,0); CHECK(1,255); CHECK(7,0xa5); CHECK(4096,0); CHECK(4096,255); for(unsigned n=0;n<4096;n++)dynamic(n,n); puts("4101 fill cases passed: bytes, surrounding bytes, tags and clobbers agree"); }
