#include <stdio.h>
struct value { long pointer; int tag; };
int main(void) { int reads=0; int saved=1; struct value __x86_pp_saved;
__x86_pp_saved=({ __label__ __x86_sv_pop_raw, __x86_sv_pop_done;
struct value __x86_sv_result={0,0};
if (saved) { __x86_sv_result.pointer=37; __x86_sv_result.tag=4; goto __x86_sv_pop_done; }
goto __x86_sv_pop_raw;
__x86_sv_pop_raw: __x86_sv_result.pointer=++reads; __x86_sv_result.tag=0;
__x86_sv_pop_done: __x86_sv_result; });
printf("%ld %d %d\n",__x86_pp_saved.pointer,__x86_pp_saved.tag,reads);
saved=0; __x86_pp_saved=({ __label__ __x86_sv_pop_raw, __x86_sv_pop_done;
struct value __x86_sv_result={0,0};
if (saved) { __x86_sv_result.pointer=37; __x86_sv_result.tag=4; goto __x86_sv_pop_done; }
goto __x86_sv_pop_raw;
__x86_sv_pop_raw: __x86_sv_result.pointer=++reads; __x86_sv_result.tag=0;
__x86_sv_pop_done: __x86_sv_result; });
printf("%ld %d %d\n",__x86_pp_saved.pointer,__x86_pp_saved.tag,reads);
return 0; }
