#include <bpf/libbpf.h>
#include <bpf/bpf.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int argc, char **argv) {
 if (argc < 4) return 64;
 struct bpf_object *obj = bpf_object__open_file(argv[1], NULL);
 if (libbpf_get_error(obj) || bpf_object__load(obj)) return 65;
 struct bpf_program *prog = bpf_object__next_program(obj, NULL);
 struct bpf_kprobe_opts opts = {.sz=sizeof(opts), .offset=0xaf};
 struct bpf_link *link = bpf_program__attach_kprobe_opts(prog, "do_check", &opts);
 if (libbpf_get_error(link)) return 66;
 int fd = bpf_object__find_map_fd_by_name(obj, "visits");
 fprintf(stderr, "full-run visit probe attached: do_check+0xaf\n");
 pid_t child = fork();
 if (!child) { execvp(argv[3], argv+3); _exit(127); }
 int status;
 if (child < 0 || waitpid(child, &status, 0) != child) return 67;
 bpf_link__destroy(link);
 FILE *f = fopen(argv[2], "w");
 if (!f) return 68;
 fprintf(f, "B\tvisits\n");
 for (uint32_t key=0; key<1048580; key++) {
  uint64_t value;
  if (bpf_map_lookup_elem(fd, &key, &value)) return 69;
  if (value) fprintf(f, "%u\t%llu\n", key, (unsigned long long)value);
 }
 fclose(f); bpf_object__close(obj);
 return WIFEXITED(status) ? WEXITSTATUS(status) : 70;
}
