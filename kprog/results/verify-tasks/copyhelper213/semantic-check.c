#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#define __BPF__ 1
typedef uint64_t __u64;
enum { X86_RAX, X86_RCX, X86_RBP, X86_RDI, X86_R12 };
#define X86_WIDTH_64 64
#define X86_SIM_TAG_MAP_VALUE 1
#define X86_OP_MOV_LOAD 1
#define X86_OP_MOV_STORE_REG 2
#define X86_OP_CMP_REG 3
static __u64 cmpflags(__u64 a,__u64 b){__u64 flags;asm volatile("cmp %2,%1; pushfq; pop %0":"=r"(flags):"r"(a),"r"(b):"cc");return flags & 0x8d5;}
static __u64 ld(void*p){__u64 x;memcpy(&x,p,8);return x;}
static void st(void*p,__u64 x){memcpy(p,&x,8);}
#define X86_SIM_L_READ_REG(a) r[a]
#define X86_SIM_L_READ_REG_PTR(a) ((void*)(uintptr_t)r[a])
#define X86_SIM_L_WRITE_REG_WIDTH(a,b,...) (r[a]=(b))
#define X86_SIM_L_REG_TAG(a) X86_SIM_TAG_MAP_VALUE
#define KPROG_PTR_ADD64_BITS(a,b) ((void*)((char*)(a)+(b)))
#define KPROG_X86_MEM_LOAD(a,...) ld(a)
#define KPROG_X86_MEM_STORE(a,w,b) st(a,b)
#define x86_sim_inline_fault_load(...) 0
#define X86_SIM_RUN_OP(op,a,b,...) do{if((op)==X86_OP_CMP_REG) flags=cmpflags(r[a],r[b]);}while(0)
static void lowered(char*src,char*dst,__u64 n,__u64*out){
 __u64 r[5]={0,0,(uintptr_t)src,(uintptr_t)dst,n},flags=0;
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __x86_native_copy_395 = X86_SIM_L_READ_REG(X86_RAX);
		do {
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_395, X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RAX, __x86_native_copy_395, X86_WIDTH_64);
		if (X86_SIM_L_REG_TAG(X86_RBP) == X86_SIM_TAG_MAP_VALUE) {
			__u64 __x86_qword_value = KPROG_X86_MEM_LOAD(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RBP), __x86_native_copy_395), X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RAX, __x86_qword_value, X86_WIDTH_64);
		} else {
			/* 0x398: mov    rax,QWORD PTR [rbp+rax*1+0x0] */
			if (!x86_sim_inline_fault_load(&__x86_inline_bindings, X86_RAX, X86_RBP, X86_WIDTH_64, X86_WIDTH_64, 0, 0, X86_MEM_AUX(X86_RAX, 0), x86_simm(0ULL))) {
				X86_SIM_RUN_OP(X86_OP_MOV_LOAD, X86_RAX, X86_RBP, X86_WIDTH_64, X86_MEM_AUX(X86_RAX, 0), 0ULL);
			}
		}
		if (X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE) {
			KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_native_copy_395), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RAX));
		} else {
			/* 0x39d: mov    QWORD PTR [rdi+rcx*1],rax */
			X86_SIM_RUN_OP(X86_OP_MOV_STORE_REG, X86_RDI, X86_RAX, X86_WIDTH_64, X86_MEM_AUX(X86_RCX, 0), 0ULL);
		}
			__x86_native_copy_395 += 8ULL;
			__u64 __x86_native_copy_395_bound = X86_SIM_L_READ_REG(X86_R12);
			asm volatile("and $4095, %0" : "+r"(__x86_native_copy_395_bound));
			if (__x86_native_copy_395 + 8ULL > __x86_native_copy_395_bound) break;
		} while (1);
		X86_SIM_L_WRITE_REG_WIDTH(X86_RAX, __x86_native_copy_395, X86_WIDTH_64);
		X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_395 + 8ULL, X86_WIDTH_64);
		/* 0x3a9: cmp    rcx,r12 */
		X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_R12, X86_WIDTH_64, 0, 0);
		goto x86_l_3ae;
	}
#endif

x86_l_3ae:out[0]=r[X86_RAX];out[1]=r[X86_RCX];out[2]=flags;
}
static void native(char*src,char*dst,__u64 n,__u64*out){
 __u64 a,c,f;
 asm volatile("xor %%eax,%%eax;1: mov %%rax,%%rcx; mov (%%rsi,%%rax),%%rax;mov %%rax,(%%rdi,%%rcx);lea 8(%%rcx),%%rax;add $16,%%rcx;cmp %%rdx,%%rcx;jbe 1b;pushfq;pop %2":"=&a"(a),"=&c"(c),"=r"(f):"S"(src),"D"(dst),"d"(n):"cc","memory");out[0]=a;out[1]=c;out[2]=f&0x8d5;
}
int main(void){unsigned char a[8400],b[8400];__u64 x[3],y[3];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned cases=0;
 for(unsigned n=8;n<=4095;n++)for(unsigned k=0;k<sizeof(shifts)/sizeof(shifts[0]);k++){
  for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
  char*as=(char*)a+32,*bs=(char*)b+32;
  native(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,y);
  if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u shift=%d\n",n,shifts[k]);return 1;}cases++;
 }
 printf("native/emitted differential cases=%u; memory, final RAX/RCX, arithmetic flags agree\n",cases);return 0;
}
