typedef unsigned u32;
u32 bounded(u32 c,u32 n) { __asm__ volatile("%0 = %0" : "+w"(c)); c &= 16383; __asm__ volatile("%0 = %0" : "+w"(c)); return (c-n)&16383; }
