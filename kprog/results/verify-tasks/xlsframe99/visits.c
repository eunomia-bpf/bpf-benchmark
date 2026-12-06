#include <bpf/libbpf.h>
#include <bpf/bpf.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/wait.h>
int main(int argc,char **argv) {
 if(argc<5)return 64;
 libbpf_set_strict_mode(LIBBPF_STRICT_ALL);
 struct bpf_object *o=bpf_object__open_file(argv[1],NULL);
 if(libbpf_get_error(o)||bpf_object__load(o))return 65;
 struct bpf_program *p=bpf_object__find_program_by_name(o,"count_visit");
 LIBBPF_OPTS(bpf_kprobe_opts,opts,.offset=0x9e);
 struct bpf_link *link=bpf_program__attach_kprobe_opts(p,"do_check",&opts);
 if(libbpf_get_error(link))return 66;
 pid_t child=fork();if(child<0)return 67;
 if(!child){execvp(argv[3],argv+3);_exit(127);}
 int status=0;waitpid(child,&status,0);bpf_link__destroy(link);
 int fd=bpf_object__find_map_fd_by_name(o,"visits");
 FILE *f=fopen(argv[2],"w");if(!f)return 68;
 fprintf(f,"B\tvisits\n");uint64_t total=0,nonzero=0;
 for(uint32_t i=0;i<1048576;i++){
  uint64_t n=0;if(bpf_map_lookup_elem(fd,&i,&n))return 69;
  fprintf(f,"%u\t%llu\n",i,(unsigned long long)n);total+=n;nonzero+=!!n;
 }
 fclose(f);printf("visit_total=%llu distinct=%llu child_status=%d\n",(unsigned long long)total,(unsigned long long)nonzero,status);
 bpf_object__close(o);return WIFEXITED(status)?WEXITSTATUS(status):70;
}
