#include <stdio.h>
extern unsigned f(unsigned);int main(void){unsigned long long h=0;for(unsigned x=0;x<65536;x++)h=h*31+f(x);printf("%llu\n",h);}
