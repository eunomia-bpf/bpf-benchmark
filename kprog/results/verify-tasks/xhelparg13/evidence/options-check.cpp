#include <bpf/bpf.h>
#include <algorithm>
#include <cerrno>
#include <vector>
#include <cstring>
#include <iostream>
#include <cassert>
// The verification utility links with -Wl,--wrap=bpf_prog_load. Keep the
// loader's flags and one stock load, with room for long bounded-loop logs.
extern "C" int __real_bpf_prog_load(enum bpf_prog_type, const char *, const char *,
    const struct bpf_insn *, size_t, struct bpf_prog_load_opts *);
extern "C" int __wrap_bpf_prog_load(enum bpf_prog_type type, const char *name,
    const char *license, const struct bpf_insn *insns, size_t count,
    struct bpf_prog_load_opts *options) {
    if (!options || !options->log_buf || !options->log_size)
        return __real_bpf_prog_load(type, name, license, insns, count, options);
    std::vector<char> log(512U * 1024 * 1024, 0);
    auto expanded = *options;
    expanded.sz = sizeof(expanded);
    expanded.log_buf = log.data(); expanded.log_size = log.size();
    const int fd = __real_bpf_prog_load(type, name, license, insns, count, &expanded);
    const int saved_errno = errno;
    const size_t length = strnlen(log.data(), log.size());
    const size_t copied = std::min(length, size_t(options->log_size - 1));
    std::memcpy(options->log_buf, log.data() + length - copied, copied);
    options->log_buf[copied] = 0;
    options->log_true_size = expanded.log_true_size;
    std::cerr << "verifier log capacity=" << log.size()
              << " required=" << expanded.log_true_size << std::endl;
    errno = saved_errno;
    return fd;
}

extern "C" int __real_bpf_prog_load(enum bpf_prog_type, const char *, const char *,
    const struct bpf_insn *, size_t, struct bpf_prog_load_opts *options) {
    assert(options->sz == sizeof(*options));
    assert(options->func_info_cnt == 2);
    assert(options->func_info_rec_size == 8);
    assert(options->log_level == 5);
    assert(options->log_size == 512U * 1024 * 1024);
    assert(options->func_info == reinterpret_cast<void *>(0x12340));
    options->log_buf[0] = 0;
    errno = EINVAL;
    return -EINVAL;
}
int main() {
    bpf_prog_load_opts options{};
    char log[4096]{};
    options.sz = sizeof(options) + 8;
    options.func_info = reinterpret_cast<void *>(0x12340);
    options.func_info_cnt = 2; options.func_info_rec_size = 8;
    options.log_buf = log; options.log_size = sizeof(log); options.log_level = 5;
    assert(__wrap_bpf_prog_load(BPF_PROG_TYPE_KPROBE,"test","GPL",nullptr,0,&options) == -EINVAL);
    assert(options.sz == sizeof(options) + 8);
    std::cout << "options copy size and metadata passed; no kernel load" << std::endl;
}
