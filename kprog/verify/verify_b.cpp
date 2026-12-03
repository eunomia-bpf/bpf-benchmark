// Verify-only load of one generated B, without a kernel service request.
//   verify-b NATIVE ENTRY PROOF_OBJ B_OBJ B_PROGRAM NATIVE_LINK PROG_TYPE [MAP_NAME MAP_ID VALUE_OFFSET|null]...
// Calls the loader library's load_trusted_worker with trusted_verify_only and no service fd (the library skips
// the service activation then): B is relocated against the given live maps and passed to bpf_prog_load; the
// kernel's verdict is printed. VERIFY_B_EXPECTED_ATTACH and VERIFY_B_ATTACH_BTF_ID (tracing and LSM programs) give the
// expected attach type and the attach target's BTF id the application used. Exit 0 accepted, 2 refused by the verifier, 1 other error.
#include "libnativeloader/include/native_loader.hpp"
#include <bpf/bpf.h>
#include <algorithm>
#include <cerrno>
#include <vector>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>

namespace native_loader::trusted { LoadedProgram load_trusted_worker(const FdLoadOptions &options); }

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

int main(int argc, char **argv) {
    try {
        if (argc < 8 || (argc - 8) % 3) throw std::runtime_error("usage: verify-b NATIVE ENTRY PROOF_OBJ B_OBJ B_PROGRAM NATIVE_LINK PROG_TYPE [MAP_NAME MAP_ID VALUE_OFFSET]...");
        native_loader::FdLoadOptions o;
        o.trusted_verify_only = true;
        o.native_object_path = argv[1]; o.symbol_name = argv[2];
        o.trusted_native_proof_path = argv[3]; o.proof_object_path = argv[4];
        o.trusted_simulator_program = argv[5]; o.native_link_path = argv[6];
        bpf_prog_info context{};
        context.type = std::strtoul(argv[7], nullptr, 10); context.gpl_compatible = 1;
        std::strncpy(context.name, argv[2], sizeof(context.name) - 1);
        o.native_context = context;
        if (const char *v = std::getenv("VERIFY_B_EXPECTED_ATTACH")) o.expected_attach_type = std::strtoul(v, nullptr, 10);
        if (const char *v = std::getenv("VERIFY_B_ATTACH_BTF_ID")) o.attach_btf_id = std::strtoul(v, nullptr, 10);
        for (int i = 8; i < argc; i += 3) {
            native_loader::TrustedMapBinding map;
            map.native_symbol = argv[i]; map.map_id = std::strtoul(argv[i + 1], nullptr, 10);
            if (std::string(argv[i + 2]) != "null") map.value_offset = std::strtoul(argv[i + 2], nullptr, 10);
            o.trusted_maps.push_back(map);
        }
        auto program = native_loader::trusted::load_trusted_worker(o);
        native_loader::close_loaded_program(&program);
        std::cout << "accepted" << std::endl;
        return 0;
    } catch (const native_loader::SimulatorVerificationError &e) {
        std::cerr << "refused: " << e.what() << '\n'; return 2;
    } catch (const std::exception &e) { std::cerr << "error: " << e.what() << '\n'; return 1; }
}
