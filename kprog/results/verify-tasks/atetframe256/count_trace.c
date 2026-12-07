#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <errno.h>
#include <poll.h>
static volatile sig_atomic_t stop;
static uint64_t counts[1048576], total, gaps, last, first;
static void done(int sig){(void)sig;stop=1;}
static void line(char *p){
 char *i=strstr(p," idx="),*n=strstr(p," n="); if(!i||!n)return;
 unsigned long idx=strtoul(i+5,NULL,0),seq=strtoul(n+3,NULL,0);
 if(idx>=1048576){fprintf(stderr,"index outside counter capacity\n");exit(3);}
 if(total && seq!=last+1)gaps++;
 if(!total)first=seq;
 last=seq;total++;counts[idx]++;
}
int main(int argc,char **argv){
 if(argc!=3)return 2;
 int fd=open(argv[1],O_RDONLY|O_NONBLOCK);if(fd<0){perror("trace input");return 2;}
 struct sigaction sa={.sa_handler=done};sigemptyset(&sa.sa_mask);sigaction(SIGTERM,&sa,NULL);
 char *buf=malloc(1048576);size_t used=0;
 for(;;){
  ssize_t n=read(fd,buf+used,1048575-used);
  if(n>0){used+=n;buf[used]=0;char *start=buf,*end;
   while((end=memchr(start,'\n',buf+used-start))){*end=0;line(start);start=end+1;}
   used=buf+used-start;memmove(buf,start,used);if(used==1048575)return 3;continue;
  }
  if(n==0)break;
  if(errno!=EAGAIN && errno!=EINTR){perror("trace read");return 2;}
  if(stop)break;
  struct pollfd p={fd,POLLIN,0};poll(&p,1,100);
 }
 if(used){buf[used]=0;line(buf);}
 FILE *out=fopen(argv[2],"wx");if(!out)return 2;
 fprintf(out,"{\"total\":%llu,\"sequence_gaps\":%llu,\"first_sequence\":%llu,\"last_sequence\":%llu,\"counts\":{",(unsigned long long)total,(unsigned long long)gaps,(unsigned long long)first,(unsigned long long)last);
 int comma=0;for(unsigned i=0;i<1048576;i++)if(counts[i]){fprintf(out,"%s\"%u\":%llu",comma?",":"",i,(unsigned long long)counts[i]);comma=1;}
 fprintf(out,"}}\n");return fclose(out)!=0;
}
