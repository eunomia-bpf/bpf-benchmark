/* Exercise each positively annotated installed program through libbpf TEST_RUN. */
#include <bpf/bpf.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc != 2) return 1;
    char *end;
    errno = 0;
    unsigned long id = strtoul(argv[1], &end, 10);
    if (errno || !*argv[1] || *end || id > 0xffffffffUL) return 1;
    int fd = bpf_prog_get_fd_by_id(id);
    if (fd < 0) { perror("open installed native program"); return 1; }
    unsigned char input[2048] = {0}, output[2048];
    struct bpf_test_run_opts options = {
        .sz = sizeof(options), .data_in = input, .data_out = output,
        .data_size_in = sizeof(input), .data_size_out = sizeof(output), .repeat = 1,
    };
    int status = bpf_prog_test_run_opts(fd, &options);
    int error = status ? errno : 0;
    close(fd);
    printf("{\"program_id\":%lu,\"status\":%d,\"errno\":%d,\"retval\":%u}\n",
           id, status, error, options.retval);
    if (status) fprintf(stderr, "native TEST_RUN: %s\n", strerror(error));
    return status ? 1 : 0;
}
