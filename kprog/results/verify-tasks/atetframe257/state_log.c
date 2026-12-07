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
long syscall(long nr,...){
 va_list ap;unsigned long a[6];va_start(ap,nr);for(int i=0;i<6;i++)a[i]=va_arg(ap,unsigned long);va_end(ap);
 long(*real_call)(long,...)=dlsym(RTLD_NEXT,"syscall");union bpf_attr *attr=(void*)a[1];
 int diagnostic=nr==SYS_bpf && a[0]==BPF_PROG_LOAD && attr->log_buf && attr->log_size;
 unsigned long original_buf=0; unsigned int original_size=0; void *capture=NULL;
 if(diagnostic){original_buf=attr->log_buf;original_size=attr->log_size;capture=calloc(1,1073741823U);if(!capture)_exit(125);attr->log_buf=(uintptr_t)capture;attr->log_size=1073741823U;attr->log_level=2|4;}
 long rc=real_call(nr,a[0],a[1],a[2],a[3],a[4],a[5]);int saved=errno;
 if(diagnostic){const char *name=getenv("STATE_LOG_FILE");if(!name)_exit(124);FILE*f=fopen(name,"wb");if(!f||fwrite(capture,1,strnlen(capture,attr->log_size),f)!=strnlen(capture,attr->log_size)||fclose(f))_exit(124);memcpy((void*)original_buf,capture,original_size);attr->log_buf=original_buf;attr->log_size=original_size;free(capture);}
 errno=saved;return rc;
}
