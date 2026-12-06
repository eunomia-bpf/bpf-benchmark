typedef unsigned int __u32; typedef unsigned long long __u64;
#define X86_RAX 0
#define X86_WIDTH_32 32
#define X86_SIM_L_WRITE_REG_WIDTH(reg,val,width) result=(val)
__u32 observe(__u32 __x86_cursor_base,__u32 __x86_cursor_advance) { __u32 result;
{ __u64 __cursor = __x86_cursor_base;
#if defined(__bpf__) || defined(__BPF__)
	  __asm__("%0 += %1\n	%0 &= 1023" : "+r"(__cursor) : "r"((__u64)__x86_cursor_advance));
#else
	  __cursor = (__cursor + __x86_cursor_advance) & 1023U;
#endif
	  X86_SIM_L_WRITE_REG_WIDTH(X86_RAX, __cursor, X86_WIDTH_32); }
return result; }
