#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <linux/bpf.h>
#define COUNTER_EVENT "agenerr130_insn"
static void write_file(const char *path,const char *text){FILE*f=fopen(path,"w");if(!f||fputs(text,f)<0||fclose(f)){perror(path);_exit(124);}}
long syscall(long nr,...){
 va_list ap;unsigned long a[6];va_start(ap,nr);for(int i=0;i<6;i++)a[i]=va_arg(ap,unsigned long);va_end(ap);
 long(*real_call)(long,...)=dlsym(RTLD_NEXT,"syscall");union bpf_attr *attr=(void*)a[1];
 int diagnostic=nr==SYS_bpf && a[0]==BPF_PROG_LOAD && attr->log_buf && attr->log_size;
 if(diagnostic){char filter[100];snprintf(filter,sizeof(filter),"common_pid == %d\n",getpid());write_file("/sys/kernel/tracing/events/kprobes/" COUNTER_EVENT "/filter",filter);write_file("/sys/kernel/tracing/events/kprobes/" COUNTER_EVENT "/enable","1\n");fprintf(stderr,"counter diagnostic pid=%d insns=%u\n",getpid(),attr->insn_cnt);}
 long rc=real_call(nr,a[0],a[1],a[2],a[3],a[4],a[5]);int saved=errno;
 if(diagnostic){write_file("/sys/kernel/tracing/events/kprobes/" COUNTER_EVENT "/enable","0\n");fprintf(stderr,"counter diagnostic syscall_rc=%ld errno=%d\n",rc,saved);}
 errno=saved;return rc;
}
