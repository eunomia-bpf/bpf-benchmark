typedef unsigned char __u8;
#define ARM64_SIM_L_LOAD_PTR_AT_INTO(OUTPUT, BASE, OFFSET)                               \
	do { void *__a64_ptr_result;                                      \
	   if (__builtin_constant_p(OFFSET) && (OFFSET) >= -32768 &&      \
	       (OFFSET) <= 32767)                                       \
		if ((OFFSET) < 0)                                       \
			__asm__ volatile("%0 = *(u64 *)(%1 %2)"            \
				: "=r"(__a64_ptr_result) : "r"(BASE), "i"(OFFSET), "m"(*(const __u8 (*)[8])((const __u8 *)(BASE) + (OFFSET)))); \
		else                                                    \
			__asm__ volatile("%0 = *(u64 *)(%1 + %2)"          \
				: "=r"(__a64_ptr_result) : "r"(BASE), "i"(OFFSET), "m"(*(const __u8 (*)[8])((const __u8 *)(BASE) + (OFFSET)))); \
	   else                                                        \
		__asm__ volatile("%0 = *(u64 *)(%1 + 0)"                  \
			: "=r"(__a64_ptr_result) : "r"((__u8 *)(BASE) + (OFFSET)), "m"(*(const __u8 (*)[8])((const __u8 *)(BASE) + (OFFSET)))); \
	   (OUTPUT) = __a64_ptr_result; } while (0)

void *positive(void *p){void *v;ARM64_SIM_L_LOAD_PTR_AT_INTO(v,p,8);return v;}
void *negative(void *p){void *v;ARM64_SIM_L_LOAD_PTR_AT_INTO(v,p,-8);return v;}
void *dynamic(void *p,long o){void *v;ARM64_SIM_L_LOAD_PTR_AT_INTO(v,p,o);return v;}
void *ordering(void **p,void *v,void *w){*p=v;void *r;ARM64_SIM_L_LOAD_PTR_AT_INTO(r,p,0);*p=w;return r;}
