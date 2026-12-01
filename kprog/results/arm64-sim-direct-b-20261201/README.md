# B from the packaged post producer, arm64_sim_direct.h before and after (2026-12-01)

Question: does the hand-edited arm64_sim_direct.h of 8ef825517f (ADRP through ARM64_SIM_L_EXEC_ADRP,
ARM64_SIM_L_VALUE forms) give the same B as the file of d8f43a7998 (ADRP through the ARM64_SIM_L_ADRP_TAG
statement expression)?

Method: `kprog/trusted_service.py generate-post 2` from a private copy of the packaged service bundle
(.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/kprog-service, user-mode AArch64 tools, host clang), on native P
from master (tracee.native.o, tetragon bpf_execve_event / bpf_generic_kprobe, built into the same root at 04:10Z,
all contain ADRP: 3769 in tracee.native.o, 59 in bpf_execve_event, 319 in bpf_generic_kprobe). Entries:
tracepoint__sched__sched_process_fork, syscall_checker (Tracee), event_execve, generic_kprobe_actions,
generic_kprobe_process_filter (Tetragon). Map declarations are synthesised hash maps of the names the
producer reports; both variants use the same metadata file. `compare_b.py` ran the before half
(direct.h of d8f43a7998); `compare_after.py` ran the after half inside a copy of the same bundle snapshot with only
arm64_sim_direct.h replaced (the live root bundle changed between the two halves, so a first after run from the live
root was discarded).

Result (all five entries): the native proof object is byte-identical; the simulator object B has identical
ELF sections (.text, maps, relocations, symbols, .BTF.ext, all non-debug data) and differs only in .debug_str, .debug_line,
.debug_line_str and .BTF, which embed the temporary build directory name and the MD5 of the generated .bpf.c that
contains that path (260 bytes of 0.5-2.3 MB differ, all inside those path strings and the 16-byte line-table MD5).
B is therefore code-identical; byte identity holds after normalising the per-build temporary directory.
A sixth entry (tracepoint__exec_test) had not finished when this receipt was written; its before B and proof are
in the work directory.
