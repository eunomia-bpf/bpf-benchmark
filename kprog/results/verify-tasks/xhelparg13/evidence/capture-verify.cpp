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
#include <bpf/bpf.h>
#include <stdio.h>
#include <errno.h>
#include <sys/uio.h>
#include <unistd.h>
extern "C" int __wrap_bpf_prog_load(enum bpf_prog_type type,const char *name,const char *license,const struct bpf_insn *insns,size_t count,struct bpf_prog_load_opts *opts) {
 struct bpf_func_info info[8]={0};
 struct iovec local={.iov_base=info,.iov_len=sizeof(info)},remote={.iov_base=(void *)opts->func_info,.iov_len=sizeof(info)};
 ssize_t n=process_vm_readv(getpid(),&local,1,&remote,1,0);
 fprintf(stderr,"CAPTURE_NO_LOAD type=%u count=%zu opts_size=%zu btf=%u func_ptr=%p func_cnt=%u rec_size=%u readable=%zd\n",type,count,opts->sz,opts->prog_btf_fd,opts->func_info,opts->func_info_cnt,opts->func_info_rec_size,n);
 for (unsigned i=0;i<opts->func_info_cnt && i<8;i++) fprintf(stderr,"func[%u] off=%u type=%u\n",i,info[i].insn_off,info[i].type_id);
 errno=EINVAL;return -EINVAL;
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
