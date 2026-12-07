
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;
#define __BPF__ 1
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_MAP_VALUE 1
enum {X86_RAX,X86_RCX,X86_RSI,X86_RDX,X86_RDI,X86_R10,X86_R15};
struct bpf_iter_num {int at,end;};
static int bpf_iter_num_new(struct bpf_iter_num *i,int a,int b){i->at=a-1;i->end=b;return 0;}
static int *bpf_iter_num_next(struct bpf_iter_num *i){return ++i->at<i->end?&i->at:0;}
static void bpf_iter_num_destroy(struct bpf_iter_num*i){(void)i;}
static __u64 ld(void*p){__u64 x;memcpy(&x,p,8);return x;}
static void st(void*p,__u64 x){memcpy(p,&x,8);}
static __u64 cmpflags(uint64_t a,uint64_t b){__u64 f;asm volatile("cmp %2,%1;pushfq;pop %0":"=r"(f):"r"(a),"r"(b):"cc");return f&0x8d5;}
#define X86_SIM_L_READ_REG(a) r[a]
#define X86_SIM_L_READ_REG_PTR(a) ((void*)(uintptr_t)r[a])
#define X86_SIM_L_WRITE_REG_WIDTH(a,b,w) (r[a]=((w)==32?(uint32_t)(b):(uint64_t)(b)))
#define X86_SIM_L_REG_TAG(a) ((a)==X86_R15?(mode&1):((mode>>1)&1))
#define KPROG_PTR_ADD64_BITS(a,b) ((void*)((char*)(a)+(b)))
#define KPROG_X86_MEM_LOAD(a,...) ld(a)
#define KPROG_X86_MEM_STORE(a,w,b) st(a,b)

#define bpf_for(pos,start,end) for(pos=(start);pos<(end);++pos)
static void lowered(char*src,char*dst,__u64 n,int mode,__u32 rem,__u64*out){__u64 r[7]={0,0,0,n,(uintptr_t)dst,0,(uintptr_t)src},flags=0;void *__x86_pair_copy_base_100=src-rem;__u32 __x86_pair_remaining_100=rem;
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __x86_native_copy_1135 = X86_SIM_L_READ_REG(X86_RCX);
		__u32 __x86_native_copy_1135_count = X86_SIM_L_READ_REG(X86_RDX) & 4095U;
		int __x86_native_copy_1135_position;
		bpf_for(__x86_native_copy_1135_position, 0, __x86_native_copy_1135_count >> 3) {
			__x86_native_copy_1135 = (__u32)__x86_native_copy_1135_position << 3;
			X86_SIM_L_WRITE_REG_WIDTH(X86_RSI, __x86_native_copy_1135, X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_1135, X86_WIDTH_64);
			__u64 __x86_native_copy_1135_offset = __x86_native_copy_1135 & 4088ULL;
		if (X86_SIM_L_REG_TAG(X86_R15) == X86_SIM_TAG_MAP_VALUE) {
			__u64 __x86_qword_value = KPROG_X86_MEM_LOAD(KPROG_PTR_ADD64_BITS(__x86_pair_copy_base_100, ((__u64)__x86_pair_remaining_100 + __x86_native_copy_1135_offset) & 4095ULL), X86_WIDTH_64);
			X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_qword_value, X86_WIDTH_64);
		} else {
			r[X86_RCX]=ld((void*)(uintptr_t)(r[X86_R15]+r[X86_RCX]));
		}
		if (X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE) {
			KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_native_copy_1135_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RCX));
		} else {
			st((void*)(uintptr_t)(r[X86_RDI]+r[X86_RSI]),r[X86_RCX]);
		}
		}
		__x86_native_copy_1135 = __x86_native_copy_1135_count & ~7U;
		X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, __x86_native_copy_1135, X86_WIDTH_64);
		X86_SIM_L_WRITE_REG_WIDTH(X86_RSI, __x86_native_copy_1135 + 8ULL, X86_WIDTH_64);
		flags=cmpflags(r[X86_RSI],r[X86_RDX]);
		goto done;
	}
#endif
done:out[0]=r[X86_RCX];out[1]=r[X86_RSI];out[2]=flags;}
static void reference(char*src,char*dst,__u64 n,__u64*out){__u64 counter=0,index,value;do{index=counter;value=ld(src+counter);st(dst+index,value);counter=index+8;index+=16;}while(index<=n);out[0]=counter;out[1]=index;out[2]=cmpflags(index,n);}
int main(void){unsigned char a[8400],b[8400];__u64 x[3],y[3];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned rems[]={0,1,7,31},cases=0;
for(unsigned n=8;n<=4095;n++)for(unsigned q=0;q<4;q++){unsigned rem=rems[q];if(rem+((n&~7U)-8)>4095)continue;for(unsigned k=0;k<8;k++)for(int mode=0;mode<4;mode++){
for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
char*as=(char*)a+64,*bs=(char*)b+64;reference(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,mode,rem,y);
if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u rem=%u shift=%d mode=%d\n",n,rem,shifts[k],mode);return 1;}cases++;}}
printf("differential cases=%u; ordered memory, final counter/index and defined comparison flags agree\n",cases);return 0;}
