#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define __bpf__ 1
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_A64_LINK(X) ((void)0)
#define ARM64_SIM_L_READ_REG(R) ((R)==2 ? length : (R)==1 ? byte : 0)
#define ARM64_SIM_L_READ_REG_PTR(R) (destination)
#define ARM64_SIM_L_REG_TAG(R) (3)
#define ARM64_SIM_L_MEMORY_TAG_TRANSFER(D,T,S,U,L,C) (++tags)
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobbers)
#define ARM64_SIM_LIBC_MEMSET() do { memset(destination,byte,length); ++fallbacks; ++tags; ++clobbers; } while(0)
static unsigned tags, clobbers, helpers, fallbacks;
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {++helpers;memcpy(d,s,n);return 0;}
static __attribute__((noinline)) void bounded(void *destination,unsigned n) {
unsigned length = n & 4095U; unsigned byte = 0;
	/* 0x0: bl 0 <memset> */
	ARM64_SIM_A64_LINK(0x4ULL);
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __fill_length = ARM64_SIM_L_READ_REG(ARM64_X2);
		int __fill_contract = ARM64_SIM_L_REG_TAG(ARM64_X0) == ARM64_SIM_TAG_MAP_VALUE &&
			(__u8)ARM64_SIM_L_READ_REG(ARM64_X1) == 0 && __fill_length <= 4096ULL;
		if (__builtin_constant_p(__fill_contract) && __fill_contract) {
			static const __u8 __fill_zero[4096] = {0};
			if (__fill_length)
				bpf_probe_read_kernel(ARM64_SIM_L_READ_REG_PTR(ARM64_X0), __fill_length, __fill_zero);
			ARM64_SIM_L_MEMORY_TAG_TRANSFER((__s64)(long)ARM64_SIM_L_READ_REG_PTR(ARM64_X0), ARM64_SIM_TAG_MAP_VALUE, 0, ARM64_SIM_TAG_SCALAR, __fill_length, 0);
			ARM64_SIM_L_HELPER_CLOBBERS();
		} else { ARM64_SIM_LIBC_MEMSET(); }
	}
#else
	ARM64_SIM_LIBC_MEMSET();
#endif
}

static __attribute__((noinline)) void fixed(void *destination,unsigned n) {
unsigned length = 4096; unsigned byte = 0;
	/* 0x0: bl 0 <memset> */
	ARM64_SIM_A64_LINK(0x4ULL);
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __fill_length = ARM64_SIM_L_READ_REG(ARM64_X2);
		int __fill_contract = ARM64_SIM_L_REG_TAG(ARM64_X0) == ARM64_SIM_TAG_MAP_VALUE &&
			(__u8)ARM64_SIM_L_READ_REG(ARM64_X1) == 0 && __fill_length <= 4096ULL;
		if (__builtin_constant_p(__fill_contract) && __fill_contract) {
			static const __u8 __fill_zero[4096] = {0};
			if (__fill_length)
				bpf_probe_read_kernel(ARM64_SIM_L_READ_REG_PTR(ARM64_X0), __fill_length, __fill_zero);
			ARM64_SIM_L_MEMORY_TAG_TRANSFER((__s64)(long)ARM64_SIM_L_READ_REG_PTR(ARM64_X0), ARM64_SIM_TAG_MAP_VALUE, 0, ARM64_SIM_TAG_SCALAR, __fill_length, 0);
			ARM64_SIM_L_HELPER_CLOBBERS();
		} else { ARM64_SIM_LIBC_MEMSET(); }
	}
#else
	ARM64_SIM_LIBC_MEMSET();
#endif
}

static __attribute__((noinline)) void nonzero(void *destination,unsigned n) {
unsigned length = n & 4095U; unsigned byte = 0xa5;
	/* 0x0: bl 0 <memset> */
	ARM64_SIM_A64_LINK(0x4ULL);
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __fill_length = ARM64_SIM_L_READ_REG(ARM64_X2);
		int __fill_contract = ARM64_SIM_L_REG_TAG(ARM64_X0) == ARM64_SIM_TAG_MAP_VALUE &&
			(__u8)ARM64_SIM_L_READ_REG(ARM64_X1) == 0 && __fill_length <= 4096ULL;
		if (__builtin_constant_p(__fill_contract) && __fill_contract) {
			static const __u8 __fill_zero[4096] = {0};
			if (__fill_length)
				bpf_probe_read_kernel(ARM64_SIM_L_READ_REG_PTR(ARM64_X0), __fill_length, __fill_zero);
			ARM64_SIM_L_MEMORY_TAG_TRANSFER((__s64)(long)ARM64_SIM_L_READ_REG_PTR(ARM64_X0), ARM64_SIM_TAG_MAP_VALUE, 0, ARM64_SIM_TAG_SCALAR, __fill_length, 0);
			ARM64_SIM_L_HELPER_CLOBBERS();
		} else { ARM64_SIM_LIBC_MEMSET(); }
	}
#else
	ARM64_SIM_LIBC_MEMSET();
#endif
}

static __attribute__((noinline)) void unbounded(void *destination,unsigned n) {
unsigned length = n; unsigned byte = 0;
	/* 0x0: bl 0 <memset> */
	ARM64_SIM_A64_LINK(0x4ULL);
#if defined(__bpf__) || defined(__BPF__)
	{
		__u64 __fill_length = ARM64_SIM_L_READ_REG(ARM64_X2);
		int __fill_contract = ARM64_SIM_L_REG_TAG(ARM64_X0) == ARM64_SIM_TAG_MAP_VALUE &&
			(__u8)ARM64_SIM_L_READ_REG(ARM64_X1) == 0 && __fill_length <= 4096ULL;
		if (__builtin_constant_p(__fill_contract) && __fill_contract) {
			static const __u8 __fill_zero[4096] = {0};
			if (__fill_length)
				bpf_probe_read_kernel(ARM64_SIM_L_READ_REG_PTR(ARM64_X0), __fill_length, __fill_zero);
			ARM64_SIM_L_MEMORY_TAG_TRANSFER((__s64)(long)ARM64_SIM_L_READ_REG_PTR(ARM64_X0), ARM64_SIM_TAG_MAP_VALUE, 0, ARM64_SIM_TAG_SCALAR, __fill_length, 0);
			ARM64_SIM_L_HELPER_CLOBBERS();
		} else { ARM64_SIM_LIBC_MEMSET(); }
	}
#else
	ARM64_SIM_LIBC_MEMSET();
#endif
}
int main(void) {
 unsigned cases=0;
 for(unsigned kind=0;kind<4;kind++)for(unsigned n=0;n<=4097;n++) {
  unsigned char data[4100];memset(data,0x55,sizeof(data));
  tags=clobbers=helpers=fallbacks=0;
  switch(kind) {case 0:bounded(data+2,n);break;case 1:fixed(data+2,n);break;case 2:nonzero(data+2,n);break;case 3:unbounded(data+2,n);break;}
  unsigned len=kind==1 ? 4096 : kind==3 ? n : n & 4095;
  for(unsigned j=0;j<4100;j++)assert(data[j]==(j>=2 && j<2+len ? (kind==2 ? 0xa5 : 0) : 0x55));
  assert(tags==1 && clobbers==1);
  if(kind<2)assert(helpers==(len!=0) && fallbacks==0);else if(kind==2 || n>4096)assert(helpers==0 && fallbacks==1);else assert(fallbacks==1 || helpers==(len!=0));
  cases++;
 }
 printf("%u zero-fill and retained-fill cases passed: bytes, suffix, tags, clobbers, selected helper and zero length\n",cases);
}