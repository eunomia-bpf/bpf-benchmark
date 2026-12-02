# arm64 root i-prev2, 2026-12-02

Root: /workspaces/kprog-raw/arm64-root-i-prev2-20261202.
The directory replaces /workspaces/kprog-raw/arm64-root-i-prev-20261202.
The task built native P and checked it offline. The coordinator stages this root on the Sparks and runs timing.

## Sources and build

build.py was committed as 1985a215743d71763424d35f8b747bdc3dd8b870 before compilation.
The recipe and ABI headers are vendor/bpf at 5aac302f8b5727f564252445d048fffe06724447,
the source commit of root i in ../bench-path-diff-20261201/root-i-build/result.json.
All four applications' C files equal bd6fae74be, the vendor/bpf version used by the May/June runs.
Three computational headers are read at bd6fae74be through Clang's file overlay:
otel/support/ebpf/tracemgmt.h, tetragon/bpf/process/generic_calls.h and tetragon/bpf/process/regs.h.
Each overlay file retains its original virtual path. The shared source tree is the compiler's source tree.

The remaining headers and options follow root i. These include native-helpers.h, native_compat.h,
core-compat.h and core-answers.py; Katran's helper header; Cilium's helper declarations and bpf.h;
OTel's bpfdefs.h; Tetragon's api.h and generated arm64 kernel types.
source-inputs.json records source revisions, header hashes, the recipe tree, guest-kernel BTF hash
and System.map hash. Every source file compiled with this setup; the build required zero source edits
and zero added compatibility headers.

The common arm64 compiler options are clang-18 --target=aarch64-linux-gnu -O3 -g -fPIC -c
-DMICRO_NATIVE -fomit-frame-pointer -march=armv8-a+lse -mtune=neoverse-n1 -mgeneral-regs-only
-mno-outline-atomics -ffixed-x26 -fno-stack-protector -fno-asynchronous-unwind-tables
-fno-unwind-tables -fno-jump-tables -fno-optimize-sibling-calls -Xclang -fembed-bitcode=all
-Wno-unknown-attributes -mllvm -switch-to-lookup=false.
The same historical file overlay is passed to every application. Per-application defines, include
paths, warnings and Tetragon's -fms-extensions follow the root i Makefile.
core-answers.py reads the sole arm64 kernel's vmlinux BTF. make -j2 runs on CPUs 16-19.
build-command.json and build.log.gz retain the exact build invocation and full output.
The staging step uses root i's merge-text.ld and write_native_manifest.py.

## Object and program counts

before-calls.tsv and after-calls.tsv cover every staged native object.
Zero BLR instructions in the rebuilt objects establishes that none retains a register-indirect
numeric helper call. CALL26 counts include helper and other named calls.

| Application | Objects before / after | Manifest entries before / after | BLR before / after | CALL26 before / after | New two-step links passed |
|---|---:|---:|---:|---:|---:|
| OTel | 1 / 1 | 26 / 26 | 4796 / 0 | 5 / 4641 | 26 / 26 |
| Cilium | 8 / 8 | 89 / 85 | 3161 / 0 | 0 / 3007 | 85 / 85 |
| Tetragon | 88 / 88 | 93 / 93 | 86271 / 0 | 439 / 60046 | 93 / 93 |
| Katran | 4 / 4 | 3 / 3 | 103 / 0 | 3 / 108 | 3 / 3 |

Cilium's four historical-only manifest entries are tail_nodeport_ipv4_dsr in bpf_host
(cilium_calls_ho and cilium_calls_ne), bpf_lxc (cilium_calls_0), and bpf_xdp.
Root i's compile options omit ENABLE_DSR. The rebuilt Cilium manifest equals root i's manifest.
before-indirect-calls.txt.gz retains the preceding instructions at every old BLR.
after-indirect-calls.txt is empty because all 101 rebuilt objects have zero BLR.

## Offline link check

check.py extends ../arm64-root-i-prev-20261202/link_check.py
(7c92185aa9 and 95340d9917). It runs this root's arm64 native-link with qemu-aarch64-static,
first --mode proof, then --mode kernel, for every manifest entry.
For a truncated program name it checks every full function symbol matching the first 15 characters.
The 207 manifest entries cover 285 full-symbol candidates: all 285 proof links and all 285 kernel links pass.
link-check.tsv gives per-entry results; link-invocations.jsonl.gz retains all 570 commands and their full output.

The helper plan uses the guest kernel's System.map names and addresses.
Contextual aliases follow native_loader.cpp's helper_alias_for_call:
bpf_get_prandom_u32 binds bpf_user_rnd_u32, and bpf_fib_lookup binds the XDP or skb variant.
The get_func_arg/get_func_ret/get_func_arg_cnt targets follow bpf_func_proto.func
in vendor/linux-framework/kernel/trace/bpf_trace.c.
called-kernel-symbols.json records each proof's called names and kernel targets.
The tail-call target is the linker's existing inline expansion.
Every selected external call has a target. Map addresses are stand-ins;
lookup/update sites and constant values require the running guest and are outside this offline check.
No guest, stock-verifier load or timing run was performed by this task.

The complete bpf_execve_event_v310.native.o retains two __kprog_core_poisoned relocations.
This object has zero entries in the generated manifest, matching root i's manifest selection.
Those unresolved calls were retained; the check supplies no target for them.

## Root and receipts

The build produced 101 objects and four manifests (built.sha256).
stage.py renamed the previous root and replaced only the four application directories.
The current root i's separate verify-init entry is also copied into the root.
root-before.sha256 and root-after.sha256 cover all 119 files in native-bpf/arm64.
root-receipt.json records counts and the unchanged root i inputs.

A checksum rsync comparison, excluding the shared post-b-cache, reports 101 changed files,
all inside the four application directories (root-diff-vs-root-i.txt).
The root i P inventory is unchanged. BCC, Tracee and the context compiler match root i.
The retained native-link hash is ee0b05a27c8c07fd021d2266ff91608ebb940c424cf5b508a3b499886d8d166d;
the loader hash is 691b851b2ffe94fa36a243387b01454c71aa88c1db7155790c6e80ada5fd1715.

The delivered root contains regular staged object files on the PVC.
Compiler intermediates, individual historical header inputs, unmerged object outputs and offline
link products under /var/tmp/kprog-tmp/rootiprev2 were removed after receipts were saved.
The next step is the coordinator's authorized Spark staging and arm64 execution.
