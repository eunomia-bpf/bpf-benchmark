#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;
#define __BPF__ 1
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_MAP_VALUE 1
enum {X86_RAX,X86_RCX,X86_RSI,X86_RDX,X86_RDI,X86_R15};
struct bpf_iter_num {int at,end;};
static int bpf_iter_num_new(struct bpf_iter_num *i,int a,int b){i->at=a-1;i->end=b;return 0;}
static int *bpf_iter_num_next(struct bpf_iter_num *i){return ++i->at<i->end?&i->at:0;}
static void bpf_iter_num_destroy(struct bpf_iter_num*i){(void)i;}
static __u64 ld(void*p){__u64 x;memcpy(&x,p,8);return x;}
static void st(void*p,__u64 x){memcpy(p,&x,8);}
static __u64 cmpflags(uint32_t a,uint32_t b){__u64 f;asm volatile("cmp %2,%1;pushfq;pop %0":"=r"(f):"r"(a),"r"(b):"cc");return f&0x8d5;}
#define KPROG_X86_SBB_RESULT(a,b,c) ((a)-(b)-(c))
#define X86_SIM_L_SET_SUB_FLAGS(a,b,v,w) (flags=cmpflags((a),(b)))
#define X86_SIM_L_READ_MEM_VALUE(...) n
#define X86_SIM_L_READ_REG(a) r[a]
#define X86_SIM_L_READ_REG_PTR(a) ((void*)(uintptr_t)r[a])
#define X86_SIM_L_WRITE_REG_WIDTH(a,b,w) (r[a]=((w)==32?(uint32_t)(b):(uint64_t)(b)))
#define X86_SIM_L_REG_TAG(a) ((a)==X86_R15?mode:1)
#define KPROG_PTR_ADD64_BITS(a,b) ((void*)((char*)(a)+(b)))
#define KPROG_X86_MEM_LOAD(a,...) ld(a)
#define KPROG_X86_MEM_STORE(a,w,b) st(a,b)
static void lowered(char*src,char*dst,__u64 n,int mode,__u64*out){__u64 r[6]={0,0,0,n,(uintptr_t)dst,(uintptr_t)src},flags=0;void *__x86_pair_copy_base_0=src;__u64 __x86_pair_remaining_0=0;
#if defined(__bpf__) || defined(__BPF__)
	{
		__u32 __x86_native_copy_1135 = X86_SIM_L_READ_REG(X86_RCX);
		do {
			X86_SIM_L_WRITE_REG_WIDTH(X86_RSI, __x86_native_copy_1135, X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_1135, X86_WIDTH_64);
			__u64 __x86_native_copy_1135_offset = __x86_native_copy_1135 & 4088ULL;
		if (X86_SIM_L_REG_TAG(X86_R15) == X86_SIM_TAG_MAP_VALUE) {
			__u64 __x86_qword_value = KPROG_X86_MEM_LOAD(KPROG_PTR_ADD64_BITS(__x86_pair_copy_base_0, ((__u64)__x86_pair_remaining_0 + __x86_native_copy_1135_offset) & 4095ULL), X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_qword_value, X86_WIDTH_64);
		} else {
			r[X86_RCX]=ld((void*)(uintptr_t)(r[X86_R15]+r[X86_RCX]));
		}
		if (X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE) {
			KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_native_copy_1135_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RCX));
		} else {
			st((void*)(uintptr_t)(r[X86_RDI]+r[X86_RSI]),r[X86_RCX]);
		}
			__x86_native_copy_1135 += 8ULL;
			__u64 __x86_native_copy_1135_bound = X86_SIM_L_READ_REG(X86_RDX);
			if (__x86_native_copy_1135 + 8ULL > __x86_native_copy_1135_bound) break;
		} while (1);
		X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_1135, X86_WIDTH_64);
		X86_SIM_L_WRITE_REG_WIDTH(X86_RSI, __x86_native_copy_1135 + 8ULL, X86_WIDTH_64);
		flags=cmpflags(r[X86_RSI],r[X86_RDX]);
		goto done;
	}
#endif
done:out[0]=r[X86_RSI];out[1]=r[X86_RCX];out[2]=flags;
}
static void native(char*src,char*dst,__u64 n,__u64*out){__u64 a,c,f;
asm volatile("xor %%ecx,%%ecx;1:mov %%rcx,%%rsi;mov (%3,%%rcx),%%rcx;mov %%rcx,(%%rdi,%%rsi);lea 8(%%rsi),%%rcx;add $16,%%rsi;cmp %%rdx,%%rsi;jbe 1b;pushfq;pop %2":"=&S"(a),"=&c"(c),"=r"(f):"r"(src),"d"(n),"D"(dst):"cc","memory");out[0]=a;out[1]=c;out[2]=f&0x8d5;}
int main(void){unsigned char a[8400],b[8400];__u64 x[3],y[3];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned cases=0;
for(unsigned n=8;n<=4095;n++)for(unsigned k=0;k<8;k++)for(int mode=0;mode<2;mode++){
for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
char*as=(char*)a+32,*bs=(char*)b+32;native(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,mode,y);
if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u shift=%d mode=%d\n",n,shifts[k],mode);return 1;}cases++;}
printf("differential cases=%u; memory, final registers and defined arithmetic flags agree\n",cases);return 0;}
