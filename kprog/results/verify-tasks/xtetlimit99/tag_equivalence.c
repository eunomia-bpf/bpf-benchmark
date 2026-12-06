typedef unsigned char u8;
typedef unsigned int u32;
u8 saved_tag(u8 tag) {
 u32 zero_mask = ((u32)tag - 1U) >> 8;
 return tag | (zero_mask & 9U);
}
#include <stdio.h>
int main(void) {
 for (unsigned t=0;t<256;++t) {
  unsigned old = t==0 ? 9 : t;
  if (saved_tag(t)!=old) return 1;
 }
 puts("256 tag cases equivalent");
}
