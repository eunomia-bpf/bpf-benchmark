#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <linux/bpf.h>
static char event_path[256];
static void event_write(const char *leaf,const char *text);
static void write_file(const char *path,const char *text){FILE*f=fopen(path,"w");if(!f||fputs(text,f)<0||fclose(f)){perror(path);_exit(124);}}
static void event_write(const char *leaf,const char *text){
 const char *event=getenv("KPROG_COUNTER_EVENT");
 if(!event || !*event){fprintf(stderr,"missing KPROG_COUNTER_EVENT\n");_exit(124);}
 int n=snprintf(event_path,sizeof(event_path),"/sys/kernel/tracing/events/kprobes/%s/%s",event,leaf);
 if(n<0 || n>=sizeof(event_path))_exit(124);
 write_file(event_path,text);
}
long syscall(long nr,...){
 va_list ap;unsigned long a[6];va_start(ap,nr);for(int i=0;i<6;i++)a[i]=va_arg(ap,unsigned long);va_end(ap);
 long(*real_call)(long,...)=dlsym(RTLD_NEXT,"syscall");union bpf_attr *attr=(void*)a[1];
 int diagnostic=nr==SYS_bpf && a[0]==BPF_PROG_LOAD && attr->log_buf && attr->log_size;
 unsigned long original_buf=0; unsigned int original_size=0; void *capture=NULL;
 if(diagnostic){original_buf=attr->log_buf;original_size=attr->log_size;capture=calloc(1,1073741823U);if(!capture)_exit(125);attr->log_buf=(uintptr_t)capture;attr->log_size=1073741823U;attr->log_level=2|4;}
 if(diagnostic){char filter[100];snprintf(filter,sizeof(filter),"common_pid == %d\n",getpid());event_write("filter",filter);event_write("enable","1\n");fprintf(stderr,"counter diagnostic pid=%d insns=%u\n",getpid(),attr->insn_cnt);}
 long rc=real_call(nr,a[0],a[1],a[2],a[3],a[4],a[5]);int saved=errno;
 if(diagnostic){event_write("enable","0\n");fprintf(stderr,"counter diagnostic syscall_rc=%ld errno=%d\n",rc,saved);}
 if(diagnostic){const char *name=getenv("STATE_LOG_FILE");if(!name)_exit(124);FILE*f=fopen(name,"wb");if(!f||fwrite(capture,1,attr->log_size,f)!=attr->log_size||fclose(f))_exit(124);memcpy((void*)original_buf,capture,original_size);attr->log_buf=original_buf;attr->log_size=original_size;free(capture);}
 errno=saved;return rc;
}
