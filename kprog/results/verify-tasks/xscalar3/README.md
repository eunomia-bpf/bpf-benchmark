# Preserve types in native stack reloads

The fresh B for post-7bhy3x is accepted by the stock verifier: 123614 processed instructions, stack depth 424. Its retained baseline was refused at B2892, with 41703 processed instructions and stack depth 440. One B was generated and loaded once. Production commit f1204c09b0413a27c1fa8d799b6cd8852dec0db9 is landed and pushed; the change is two added lines and one removed line in x86_sim_inline.h.

RSP carries a native stack offset while its register cell has a scalar tag. The fault-load lowering introduced by 0dfb182f74 tested only that tag and sent stack MOV reads through bpf_probe_read_kernel. This discarded the stack cell's saved pointer metadata. At P 0x7fc, bpf_map_lookup_elem returns a cilium_lxc pointer; P 0x804 spills RAX to [RSP+56]. P 0x11bc reloads the pointer and P 0x11c1 tests BYTE [RAX+8]. The retained B2879 probe read made the reload scalar and B2892 failed. The correction excludes RSP from scalar probe lowering and retains the existing typed stack-load path.

The six memory-first CMP/TEST instructions have no native linker recovery entry. x86_load_sites requires operand zero to be a GPR, so adding probe-read recovery to these instructions would change P's fault behavior. compare-recovery.txt records each request and the source rule. The remaining comparisons require pointer-provenance diagnosis or a fresh B using the stack correction; this finding alone does not classify them as P-side failures.

| Scope | Application | Before accepted/refused | After accepted/refused | New B / loads |
|---|---|---|---|---|
| All 68 selected requests | Cilium | 0/17 | 1/16 | 1/1 |
| All 68 selected requests | OTel | 0/2 | 0/2 | 0/0 |
| All 68 selected requests | Tracee | 0/49 | 0/49 | 0/0 |
| Later 26 scalar-memory sites | Cilium | 0/12 | 1/11 | 1/1 |
| Later 26 scalar-memory sites | Tracee | 0/14 | 0/14 | 0/0 |

Only post-7bhy3x has a fresh verdict in this session; other verdicts are retained from xscalar2. Application-wide counts come from the coordinator census. The selected requests had zero accepted baselines, and the new load adds one acceptance. programs.tsv retains baseline identities and records the fresh generation and load separately. source-identity.json names the generation HEAD plus its exact diff size, landed commit, binary hashes, and verification-tool commit. The patch was checked with git diff --check and the stock per-program loader. No verification-tool source changed.

The next step is one fresh generation and stock load each for post-JQno3I and post-lDNzGx at the landed correction, then pointer-provenance work on the remaining stores. Start with programs.tsv, native-stack-evidence.txt and x86_sim_inline_fault_load in kprog/x86/x86_sim_inline.h. Requests come from /workspaces/kprog-raw/verify-separate-20261201/requests.tsv. Raw candidate data are /workspaces/kprog-raw/xscalar3/. Generation and guest jobs completed; no task process remains.
