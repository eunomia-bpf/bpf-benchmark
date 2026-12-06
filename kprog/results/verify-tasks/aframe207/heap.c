#define _GNU_SOURCE
#include <stdlib.h>
#include <stdint.h>
#include <unistd.h>
#include <stdio.h>
#include <execinfo.h>
#include <dlfcn.h>
#include <malloc.h>
extern void *__libc_malloc(size_t); extern void *__libc_calloc(size_t,size_t); extern void *__libc_realloc(void*,size_t); extern void __libc_free(void*);
#define N (1<<20)
#define K 4096
struct slot {void *ptr; size_t bytes; unsigned group;};
struct group {void *frames[20]; size_t live,total; unsigned n;};
static struct slot slots[N];static struct group groups[K];static unsigned ng;static __thread int inside;static int dumped;
static void dump(void){if(dumped)return;dumped=1; char buf[512];int z=snprintf(buf,sizeof buf,"HEAP groups=%u large_min=4096 small_sample=1/64\n",ng);write(2,buf,z);for(unsigned i=0;i<ng;i++)if(groups[i].live>1048576){z=snprintf(buf,sizeof buf,"GROUP %u live=%zu total=%zu\n",i,groups[i].live,groups[i].total);write(2,buf,z);for(unsigned j=0;j<groups[i].n;j++){Dl_info info={0};dladdr(groups[i].frames[j],&info);z=snprintf(buf,sizeof buf,"FRAME %s 0x%lx %s\n",info.dli_fname?info.dli_fname:"?",(unsigned long)((char*)groups[i].frames[j]-(char*)info.dli_fbase),info.dli_sname?info.dli_sname:"?");write(2,buf,z);}}}
static void remove_ptr(void*p){unsigned h=((uintptr_t)p>>4)&(N-1);while(slots[h].ptr){if(slots[h].ptr==p){groups[slots[h].group].live-=slots[h].bytes;slots[h].ptr=(void*)1;return;}h=(h+1)&(N-1);}}
static void add_ptr(void*p,size_t n){if(!p){dump();return;}if(n<4096 && ((((uintptr_t)p>>4)*11400714819323198485ULL)>>58)!=0)return; if(n<4096)n*=64;void*fs[20];int cnt=backtrace(fs,20);unsigned g;for(g=0;g<ng;g++){if(groups[g].n!=(unsigned)cnt)continue;unsigned j;for(j=0;j<(unsigned)cnt;j++)if(groups[g].frames[j]!=fs[j])break;if(j==(unsigned)cnt)break;}if(g==ng){if(ng==K)return;ng++;groups[g].n=cnt;for(int j=0;j<cnt;j++)groups[g].frames[j]=fs[j];}unsigned h=((uintptr_t)p>>4)&(N-1);while(slots[h].ptr && slots[h].ptr!=(void*)1)h=(h+1)&(N-1);slots[h]=(struct slot){p,n,g};groups[g].live+=n;groups[g].total+=n;}
void*malloc(size_t n){void*p=__libc_malloc(n);if(!inside){inside=1;add_ptr(p,n);inside=0;}return p;}
void*calloc(size_t a,size_t b){void*p=__libc_calloc(a,b);if(!inside){inside=1;add_ptr(p,a*b);inside=0;}return p;}
void free(void*p){if(!inside&&p){inside=1;remove_ptr(p);inside=0;}__libc_free(p);}
void*realloc(void*p,size_t n){if(inside)return __libc_realloc(p,n);inside=1;void*q=__libc_realloc(p,n);if(q||n==0)remove_ptr(p);add_ptr(q,n);inside=0;return q;}

extern void *__libc_memalign(size_t,size_t);
void *memalign(size_t a,size_t n){void*p=__libc_memalign(a,n);if(!inside){inside=1;add_ptr(p,n);inside=0;}return p;}
int posix_memalign(void **p,size_t a,size_t n){void*q=memalign(a,n);if(!q)return 12;*p=q;return 0;}
void *aligned_alloc(size_t a,size_t n){return memalign(a,n);}
