#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#define __BPF__ 1
typedef uint64_t __u64;
typedef uint32_t __u32;
struct bpf_iter_num { int current, end, value; };
static int bpf_iter_num_new(struct bpf_iter_num *it,int start,int end){it->current=start;it->end=end;return 0;}
static int *bpf_iter_num_next(struct bpf_iter_num *it){if(it->current>=it->end)return NULL;it->value=it->current++;return &it->value;}
static void bpf_iter_num_destroy(struct bpf_iter_num *it){(void)it;}

enum { X86_RCX, X86_RSI, X86_R15, X86_RDI, X86_RDX };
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
 void *__x86_pair_copy_base_10b0=src-(4096-n); __u64 __x86_pair_remaining_10b0=4096-n;
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __x86_native_copy_1135 = X86_SIM_L_READ_REG(X86_RCX);
		__u32 __x86_native_copy_1135_count = X86_SIM_L_READ_REG(X86_RDX) & 4095U;
		int __x86_native_copy_1135_position;
		for (struct bpf_iter_num __x86_copy_it __attribute__((aligned(8), cleanup(bpf_iter_num_destroy))), *__x86_copy_init __attribute__((unused)) = (bpf_iter_num_new(&__x86_copy_it, 0, __x86_native_copy_1135_count >> 3), (void)bpf_iter_num_destroy, (void *)0); ({ int *__x86_copy_next = bpf_iter_num_next(&__x86_copy_it); __x86_copy_next && ((__x86_native_copy_1135_position = *__x86_copy_next), 1); }); ) {
			__x86_native_copy_1135 = ((__u32)__x86_native_copy_1135_position & 511U) << 3;
			X86_SIM_L_WRITE_REG_WIDTH(X86_RSI, __x86_native_copy_1135, X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_1135, X86_WIDTH_64);
			__u64 __x86_native_copy_1135_offset = __x86_native_copy_1135 & 4088ULL;
		if (X86_SIM_L_REG_TAG(X86_R15) == X86_SIM_TAG_MAP_VALUE) {
			__u64 __x86_qword_value = KPROG_X86_MEM_LOAD(KPROG_PTR_ADD64_BITS(__x86_pair_copy_base_10b0, ((__u64)__x86_pair_remaining_10b0 + __x86_native_copy_1135_offset) & 4095ULL), X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_qword_value, X86_WIDTH_64);
		} else {
			/* 0x1138: mov    rcx,QWORD PTR [r15+rcx*1] */
			if (!x86_sim_inline_fault_load(&__x86_inline_bindings, X86_RCX, X86_R15, X86_WIDTH_64, X86_WIDTH_64, 0, 0, X86_MEM_AUX(X86_RCX, 0), x86_simm(0ULL))) {
				X86_SIM_RUN_OP(X86_OP_MOV_LOAD, X86_RCX, X86_R15, X86_WIDTH_64, X86_MEM_AUX(X86_RCX, 0), 0ULL);
			}
		}
		if (X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE) {
			KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_native_copy_1135_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RCX));
		} else {
			/* 0x113c: mov    QWORD PTR [rdi+rsi*1],rcx */
			X86_SIM_RUN_OP(X86_OP_MOV_STORE_REG, X86_RDI, X86_RCX, X86_WIDTH_64, X86_MEM_AUX(X86_RSI, 0), 0ULL);
		}
		}
		__x86_native_copy_1135 = __x86_native_copy_1135_count & ~7U;
		X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_1135, X86_WIDTH_64);
		X86_SIM_L_WRITE_REG_WIDTH(X86_RSI, __x86_native_copy_1135 + 8ULL, X86_WIDTH_64);
		/* 0x1148: cmp    rsi,rdx */
		X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RSI, X86_RDX, X86_WIDTH_64, 0, 0);
		goto x86_l_114d;
	}
#endif
x86_l_114d:out[0]=r[X86_RCX];out[1]=r[X86_RSI];out[2]=flags;
}
static void native(char*src,char*dst,__u64 n,__u64*out){
 __u64 a,c,f; register char *base asm("r8")=src;
 asm volatile("xor %%ecx,%%ecx;1: mov %%rcx,%%rsi; mov (%%r8,%%rcx),%%rcx;mov %%rcx,(%%rdi,%%rsi);lea 8(%%rsi),%%rcx;add $16,%%rsi;cmp %%rdx,%%rsi;jbe 1b;pushfq;pop %2":"=&c"(a),"=&S"(c),"=r"(f):"r"(base),"D"(dst),"d"(n):"cc","memory");out[0]=a;out[1]=c;out[2]=f&0x8d5;
}
int main(void){unsigned char a[16400],b[16400];__u64 x[3],y[3];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned cases=0;
 for(unsigned n=8;n<=4095;n++)for(unsigned k=0;k<sizeof(shifts)/sizeof(shifts[0]);k++){
  for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
  char*as=(char*)a+32+(4096-n),*bs=(char*)b+32+(4096-n);
  native(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,y);
  if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u shift=%d\n",n,shifts[k]);return 1;}cases++;
 }
 printf("native/emitted differential cases=%u; memory, final RCX/RSI, arithmetic flags agree\n",cases);return 0;
}
