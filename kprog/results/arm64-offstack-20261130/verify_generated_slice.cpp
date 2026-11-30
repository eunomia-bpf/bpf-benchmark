#include "../../libnativeloader/src/native_loader_internal.hpp"
#include <iostream>
int main(int argc, char **argv) {
    if (argc != 3) return 2;
    try {
        native_loader::FdLoadOptions options;
        options.native_context = bpf_prog_info{};
        options.native_context->type = BPF_PROG_TYPE_SCHED_CLS;
        options.native_context->gpl_compatible = 1;
        options.proof_object_path = argv[1];
        options.native_object_path = argv[2];
        options.trusted_simulator_program = "recorded_headlen_arm64_sim_xdp";
        auto loaded = native_loader::internal::verify_generated_b(options);
        if (loaded.prog_fd < 0) throw std::runtime_error("missing verifier descriptor");
        native_loader::close_loaded_program(&loaded);
        std::cout << "stock verifier accepted; descriptor closed; no attach or execution\n";
        return 0;
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
