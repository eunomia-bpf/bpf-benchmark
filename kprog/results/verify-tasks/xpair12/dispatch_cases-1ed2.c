
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <linux/bpf.h>
#include <bpf_helpers.h>
static unsigned calls, errors;
static long fixture_probe(void *dst, unsigned size, const void *src) {
 unsigned fail=(errors >> (calls++ % 13))&1;
 if(fail) { memset(dst,0,size); return -1; }
 memcpy(dst,src,size); return 0;
}
#define bpf_probe_read_kernel fixture_probe
#include "kprog/x86/x86_sim_inline.h"
unsigned long native_lab_entry_input(unsigned int kind) { return 0; }
#undef NATIVE_LAB_ENTRY_INPUT
#define NATIVE_LAB_ENTRY_INPUT(K) 0ULL

X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_X86_OP_ALU_IMM, X86_OP_ALU_IMM)
X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_X86_OP_CMP_REG, X86_OP_CMP_REG)
X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_X86_OP_LEA, X86_OP_LEA)
X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_X86_OP_MOV_LOAD, X86_OP_MOV_LOAD)
X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_X86_OP_MOV_REG, X86_OP_MOV_REG)
X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_X86_OP_MOV_STORE_REG, X86_OP_MOV_STORE_REG)
static void run_0(unsigned char *memory,unsigned count,int delta,unsigned source_tag,unsigned dest_tag,unsigned long long *out) {

 X86_SIM_ENTRY_RAW(0);
 memset(&__x86_local_gprs,0,sizeof(__x86_local_gprs));
 X86_SIM_BIND_INLINE();
 X86_SIM_L_WRITE_REG_PTR_TAG(X86_RBX, memory+128, source_tag);
 X86_SIM_L_WRITE_REG_PTR_TAG(X86_RDI, memory+128+delta, dest_tag);
 X86_SIM_L_WRITE_REG_WIDTH(X86_RBP,count,X86_WIDTH_32);
 X86_SIM_L_STACK_VALUES_SAVE(0,8,(void *)1234,X86_SIM_TAG_STACK);

x86_l_1ed2:;
	/* 0x1ed2: mov    eax,ecx */
	X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RAX, X86_RCX, X86_WIDTH_32, 0, 0);
	/* 0x1ed4: mov    rdx,QWORD PTR [rbx+rax*1] */
	if (!x86_sim_inline_fault_load(&__x86_inline_bindings, X86_RDX, X86_RBX, X86_WIDTH_64, X86_WIDTH_64, 0, 0, X86_MEM_AUX(X86_RAX, 0), x86_simm(0ULL))) {
		X86_SIM_RUN_OP(X86_OP_MOV_LOAD, X86_RDX, X86_RBX, X86_WIDTH_64, X86_MEM_AUX(X86_RAX, 0), 0ULL);
	}
	/* 0x1ed8: mov    QWORD PTR [rdi+rax*1],rdx */
	X86_SIM_RUN_OP(X86_OP_MOV_STORE_REG, X86_RDI, X86_RDX, X86_WIDTH_64, X86_MEM_AUX(X86_RAX, 0), 0ULL);
	/* 0x1edc: lea    eax,[rcx+0x8] */
	X86_SIM_RUN_OP(X86_OP_LEA, X86_RAX, X86_RCX, X86_WIDTH_32, X86_MEM_AUX(X86_REG_NONE, 0), 8ULL);
	/* 0x1edf: add    ecx,0x10 */
	X86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, X86_WIDTH_32, X86_ALU_ADD, 16ULL);
	/* 0x1ee2: cmp    ecx,ebp */
	X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_RBP, X86_WIDTH_32, 0, 0);
	/* 0x1ee4: mov    ecx,eax */
	X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RCX, X86_RAX, X86_WIDTH_32, 0, 0);
if (__x86_cf || __x86_zf) goto x86_l_1ed2;

x86_l_1ee8:;
 for(unsigned r=0;r<16;++r) {
  out[r]=X86_SIM_L_READ_REG(r);
  if(r==X86_RBX || r==X86_RDI) out[r]=0;
 }
 out[16]=__x86_cf | (__x86_zf<<1) | (__x86_sf<<2) | (__x86_of<<3) | (__x86_pf<<4) | (__x86_af<<5);
 out[17]=calls;
 struct x86_sim_stack_value saved=X86_SIM_L_STACK_VALUES_READ(0,8);
 out[18]=saved.tag;
}

static void run_1(unsigned char *memory,unsigned count,int delta,unsigned source_tag,unsigned dest_tag,unsigned long long *out) {

 X86_SIM_ENTRY_RAW(0);
 memset(&__x86_local_gprs,0,sizeof(__x86_local_gprs));
 X86_SIM_BIND_INLINE();
 X86_SIM_L_WRITE_REG_PTR_TAG(X86_RBX, memory+128, source_tag);
 X86_SIM_L_WRITE_REG_PTR_TAG(X86_RDI, memory+128+delta, dest_tag);
 X86_SIM_L_WRITE_REG_WIDTH(X86_RBP,count,X86_WIDTH_32);
 X86_SIM_L_STACK_VALUES_SAVE(0,8,(void *)1234,X86_SIM_TAG_STACK);

	{
		if (X86_SIM_L_REG_TAG(X86_RBX) == X86_SIM_TAG_SCALAR && X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_SCALAR) {
			__u32 __x86_word_test;
			do {
				/* 0x1ed2: mov    eax,ecx */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RAX, X86_RCX, X86_WIDTH_32, 0, 0);
				__u64 __x86_word_offset = X86_SIM_L_READ_REG(X86_RAX) & 120ULL;
				void *__x86_word_src = X86_SIM_L_READ_REG_PTR(X86_RBX);
				__u64 __x86_word_value = 0;
				bpf_probe_read_kernel(&__x86_word_value, 8, (const void *)(X86_SIM_L_READ_REG(X86_RBX) + __x86_word_offset));
				X86_SIM_L_WRITE_REG_WIDTH(X86_RDX, __x86_word_value, X86_WIDTH_64);
				X86_SIM_L_STACK_VALUES_CLEAR();
				KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_word_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RDX));
				__x86_word_test = (__u32)X86_SIM_L_READ_REG(X86_RCX) + 16U;
				/* 0x1edc: lea    eax,[rcx+0x8] */
				X86_SIM_RUN_OP(X86_OP_LEA, X86_RAX, X86_RCX, X86_WIDTH_32, X86_MEM_AUX(X86_REG_NONE, 0), 8ULL);
				/* 0x1edf: add    ecx,0x10 */
				X86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, X86_WIDTH_32, X86_ALU_ADD, 16ULL);
				/* 0x1ee2: cmp    ecx,ebp */
				X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_RBP, X86_WIDTH_32, 0, 0);
				/* 0x1ee4: mov    ecx,eax */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RCX, X86_RAX, X86_WIDTH_32, 0, 0);
			} while (__x86_word_test <= (__u32)X86_SIM_L_READ_REG(X86_RBP));
			goto x86_l_1ee8;
		}
	}
	{
		if (X86_SIM_L_REG_TAG(X86_RBX) == X86_SIM_TAG_SCALAR && X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE) {
			__u32 __x86_word_test;
			do {
				/* 0x1ed2: mov    eax,ecx */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RAX, X86_RCX, X86_WIDTH_32, 0, 0);
				__u64 __x86_word_offset = X86_SIM_L_READ_REG(X86_RAX) & 120ULL;
				void *__x86_word_src = X86_SIM_L_READ_REG_PTR(X86_RBX);
				__u64 __x86_word_value = 0;
				bpf_probe_read_kernel(&__x86_word_value, 8, (const void *)(X86_SIM_L_READ_REG(X86_RBX) + __x86_word_offset));
				X86_SIM_L_WRITE_REG_WIDTH(X86_RDX, __x86_word_value, X86_WIDTH_64);
				KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_word_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RDX));
				__x86_word_test = (__u32)X86_SIM_L_READ_REG(X86_RCX) + 16U;
				/* 0x1edc: lea    eax,[rcx+0x8] */
				X86_SIM_RUN_OP(X86_OP_LEA, X86_RAX, X86_RCX, X86_WIDTH_32, X86_MEM_AUX(X86_REG_NONE, 0), 8ULL);
				/* 0x1edf: add    ecx,0x10 */
				X86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, X86_WIDTH_32, X86_ALU_ADD, 16ULL);
				/* 0x1ee2: cmp    ecx,ebp */
				X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_RBP, X86_WIDTH_32, 0, 0);
				/* 0x1ee4: mov    ecx,eax */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RCX, X86_RAX, X86_WIDTH_32, 0, 0);
			} while (__x86_word_test <= (__u32)X86_SIM_L_READ_REG(X86_RBP));
			goto x86_l_1ee8;
		}
	}
	{
		if (X86_SIM_L_REG_TAG(X86_RBX) == X86_SIM_TAG_MAP_VALUE && X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_SCALAR) {
			__u32 __x86_word_test;
			do {
				/* 0x1ed2: mov    eax,ecx */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RAX, X86_RCX, X86_WIDTH_32, 0, 0);
				__u64 __x86_word_offset = X86_SIM_L_READ_REG(X86_RAX) & 120ULL;
				void *__x86_word_src = X86_SIM_L_READ_REG_PTR(X86_RBX);
				__u64 __x86_word_value = X86_SIM_L_NATIVE_DATA_LOAD(__x86_word_src, __x86_word_offset, X86_WIDTH_64);
				X86_SIM_L_WRITE_REG_WIDTH(X86_RDX, __x86_word_value, X86_WIDTH_64);
				X86_SIM_L_STACK_VALUES_CLEAR();
				KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_word_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RDX));
				__x86_word_test = (__u32)X86_SIM_L_READ_REG(X86_RCX) + 16U;
				/* 0x1edc: lea    eax,[rcx+0x8] */
				X86_SIM_RUN_OP(X86_OP_LEA, X86_RAX, X86_RCX, X86_WIDTH_32, X86_MEM_AUX(X86_REG_NONE, 0), 8ULL);
				/* 0x1edf: add    ecx,0x10 */
				X86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, X86_WIDTH_32, X86_ALU_ADD, 16ULL);
				/* 0x1ee2: cmp    ecx,ebp */
				X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_RBP, X86_WIDTH_32, 0, 0);
				/* 0x1ee4: mov    ecx,eax */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RCX, X86_RAX, X86_WIDTH_32, 0, 0);
			} while (__x86_word_test <= (__u32)X86_SIM_L_READ_REG(X86_RBP));
			goto x86_l_1ee8;
		}
	}
	{
		if (X86_SIM_L_REG_TAG(X86_RBX) == X86_SIM_TAG_MAP_VALUE && X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE) {
			__u32 __x86_word_test;
			do {
				/* 0x1ed2: mov    eax,ecx */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RAX, X86_RCX, X86_WIDTH_32, 0, 0);
				__u64 __x86_word_offset = X86_SIM_L_READ_REG(X86_RAX) & 120ULL;
				void *__x86_word_src = X86_SIM_L_READ_REG_PTR(X86_RBX);
				__u64 __x86_word_value = X86_SIM_L_NATIVE_DATA_LOAD(__x86_word_src, __x86_word_offset, X86_WIDTH_64);
				X86_SIM_L_WRITE_REG_WIDTH(X86_RDX, __x86_word_value, X86_WIDTH_64);
				KPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR(X86_RDI), __x86_word_offset), X86_WIDTH_64, X86_SIM_L_READ_REG(X86_RDX));
				__x86_word_test = (__u32)X86_SIM_L_READ_REG(X86_RCX) + 16U;
				/* 0x1edc: lea    eax,[rcx+0x8] */
				X86_SIM_RUN_OP(X86_OP_LEA, X86_RAX, X86_RCX, X86_WIDTH_32, X86_MEM_AUX(X86_REG_NONE, 0), 8ULL);
				/* 0x1edf: add    ecx,0x10 */
				X86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, X86_WIDTH_32, X86_ALU_ADD, 16ULL);
				/* 0x1ee2: cmp    ecx,ebp */
				X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_RBP, X86_WIDTH_32, 0, 0);
				/* 0x1ee4: mov    ecx,eax */
				X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RCX, X86_RAX, X86_WIDTH_32, 0, 0);
			} while (__x86_word_test <= (__u32)X86_SIM_L_READ_REG(X86_RBP));
			goto x86_l_1ee8;
		}
	}
x86_l_1ed2:;
	/* 0x1ed2: mov    eax,ecx */
	X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RAX, X86_RCX, X86_WIDTH_32, 0, 0);
	/* 0x1ed4: mov    rdx,QWORD PTR [rbx+rax*1] */
	if (!x86_sim_inline_fault_load(&__x86_inline_bindings, X86_RDX, X86_RBX, X86_WIDTH_64, X86_WIDTH_64, 0, 0, X86_MEM_AUX(X86_RAX, 0), x86_simm(0ULL))) {
		X86_SIM_RUN_OP(X86_OP_MOV_LOAD, X86_RDX, X86_RBX, X86_WIDTH_64, X86_MEM_AUX(X86_RAX, 0), 0ULL);
	}
	/* 0x1ed8: mov    QWORD PTR [rdi+rax*1],rdx */
	X86_SIM_RUN_OP(X86_OP_MOV_STORE_REG, X86_RDI, X86_RDX, X86_WIDTH_64, X86_MEM_AUX(X86_RAX, 0), 0ULL);
	/* 0x1edc: lea    eax,[rcx+0x8] */
	X86_SIM_RUN_OP(X86_OP_LEA, X86_RAX, X86_RCX, X86_WIDTH_32, X86_MEM_AUX(X86_REG_NONE, 0), 8ULL);
	/* 0x1edf: add    ecx,0x10 */
	X86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, X86_WIDTH_32, X86_ALU_ADD, 16ULL);
	/* 0x1ee2: cmp    ecx,ebp */
	X86_SIM_RUN_OP(X86_OP_CMP_REG, X86_RCX, X86_RBP, X86_WIDTH_32, 0, 0);
	/* 0x1ee4: mov    ecx,eax */
	X86_SIM_RUN_OP(X86_OP_MOV_REG, X86_RCX, X86_RAX, X86_WIDTH_32, 0, 0);
if (__x86_cf || __x86_zf) goto x86_l_1ed2;

x86_l_1ee8:;
 for(unsigned r=0;r<16;++r) {
  out[r]=X86_SIM_L_READ_REG(r);
  if(r==X86_RBX || r==X86_RDI) out[r]=0;
 }
 out[16]=__x86_cf | (__x86_zf<<1) | (__x86_sf<<2) | (__x86_of<<3) | (__x86_pf<<4) | (__x86_af<<5);
 out[17]=calls;
 struct x86_sim_stack_value saved=X86_SIM_L_STACK_VALUES_READ(0,8);
 out[18]=saved.tag;
}


int main(void) {
 unsigned cases=0;
 for(unsigned n=8;n<=110;++n) for(int delta=-9;delta<=9;++delta)
 for(unsigned s=0;s<2;++s) for(unsigned d=0;d<2;++d)
 for(unsigned faults=0;faults<4;++faults) {
  unsigned char a[512],b[512]; unsigned long long x[19],y[19];
  for(unsigned k=0;k<512;++k) a[k]=b[k]=(k*13+7)%251;
  unsigned st=s?X86_SIM_TAG_MAP_VALUE:X86_SIM_TAG_SCALAR;
  unsigned dt=d?X86_SIM_TAG_MAP_VALUE:X86_SIM_TAG_SCALAR;
  errors=faults==0?0:faults==1?8191:faults==2?2730:5461;
  calls=0;run_0(a,n,delta,st,dt,x);
  calls=0;run_1(b,n,delta,st,dt,y);
  if(memcmp(a,b,512)||memcmp(x,y,sizeof x)) {
   fprintf(stderr,"mismatch n=%u delta=%d s=%u d=%u faults=%u\n",n,delta,s,d,faults);return 1;
  }
  ++cases;
 }
 printf("passed %u memory/register/flag/recovery/metadata comparisons\n",cases);
}
