#include <stdint.h>
#include <assert.h>
#include <stdio.h>
static uint64_t native(uint64_t a,uint64_t b,unsigned scale,int disp){uint64_t out=~0ULL;
if(scale==0 && disp==-8) { __asm__("leal -8(%1,%2,1), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==0 && disp==0) { __asm__("leal 0(%1,%2,1), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==0 && disp==8) { __asm__("leal 8(%1,%2,1), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==1 && disp==-8) { __asm__("leal -8(%1,%2,2), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==1 && disp==0) { __asm__("leal 0(%1,%2,2), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==1 && disp==8) { __asm__("leal 8(%1,%2,2), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==2 && disp==-8) { __asm__("leal -8(%1,%2,4), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==2 && disp==0) { __asm__("leal 0(%1,%2,4), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==2 && disp==8) { __asm__("leal 8(%1,%2,4), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==3 && disp==-8) { __asm__("leal -8(%1,%2,8), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==3 && disp==0) { __asm__("leal 0(%1,%2,8), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
if(scale==3 && disp==8) { __asm__("leal 8(%1,%2,8), %k0":"=r"(out):"r"(a),"r"(b)); return out; }
assert(0);return 0;}
int main(void){uint64_t inputs[]={0,1,3,0x7fffffffULL,0x80000000ULL,0xfffffffeULL,0xffffffffULL,0x100000000ULL,0x8000000000000000ULL,~0ULL};unsigned cases=0;
for(unsigned i=0;i<10;i++)for(unsigned j=0;j<10;j++)for(unsigned k=0;k<4;k++)for(int d=-8;d<=8;d+=8){uint64_t a=inputs[i],b=inputs[j];uint64_t expected=(uint32_t)((uint64_t)(int64_t)d+a+(b<<k));assert(native(a,b,k,d)==expected);cases++;}printf("LEA32 native comparison passed: %u cases\n",cases);}
