typedef unsigned char __u8; typedef unsigned int __u32; typedef unsigned long long __u64;
#define X86_SIM_TAG_SPILLED_SCALAR 9U
__u8 saved_tag(__u8 tag) {
__u64 __x86_sv_at=0; __u8 __x86_sv_tag=tag; 
         /* Byte tags: only zero underflows above bit seven. */ 
         __u32 __x86_sv_zero=((__u32)__x86_sv_tag-1U)>>8; 
         __x86_sv_tag |= __x86_sv_zero & X86_SIM_TAG_SPILLED_SCALAR;
return __x86_sv_tag; }

#include <stdio.h>
int main(void){ for(unsigned t=0;t<256;++t) if(saved_tag(t)!=(t ? t:9)) return 1; puts("256 emitted-tag cases equivalent");}
