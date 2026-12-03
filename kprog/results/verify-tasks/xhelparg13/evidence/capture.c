#include <bpf/bpf.h>
#include <stdio.h>
#include <errno.h>
#include <sys/uio.h>
#include <unistd.h>
int bpf_prog_load(enum bpf_prog_type type,const char *name,const char *license,const struct bpf_insn *insns,size_t count,struct bpf_prog_load_opts *opts) {
 struct bpf_func_info info[8]={0};
 struct iovec local={.iov_base=info,.iov_len=sizeof(info)},remote={.iov_base=(void *)opts->func_info,.iov_len=sizeof(info)};
 ssize_t n=process_vm_readv(getpid(),&local,1,&remote,1,0);
 fprintf(stderr,"CAPTURE_NO_LOAD type=%u count=%zu opts_size=%zu btf=%u func_ptr=%p func_cnt=%u rec_size=%u readable=%zd\n",type,count,opts->sz,opts->prog_btf_fd,opts->func_info,opts->func_info_cnt,opts->func_info_rec_size,n);
 for (unsigned i=0;i<opts->func_info_cnt && i<8;i++) fprintf(stderr,"func[%u] off=%u type=%u\n",i,info[i].insn_off,info[i].type_id);
 errno=EINVAL;return -EINVAL;
}
