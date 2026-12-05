typedef unsigned int u32;
u32 old_normalize(u32 c,u32 n) { c &= 16383; __asm__ volatile("" : "+r"(c)); return (c-n)&16383; }
u32 new_normalize(u32 c,u32 n) { __asm__ volatile("" : "+r"(c)); c &= 16383; __asm__ volatile("" : "+r"(c)); return (c-n)&16383; }
u32 old_known(u32 c,u32 n) { c &= 16383; return old_normalize(c,n); }
u32 new_known(u32 c,u32 n) { c &= 16383; return new_normalize(c,n); }
