# xexload diagnosis, 2026-12-03

The scalar-address group in the retained census at kprog/results/verify-census-x86/20261203T0600Z contains 210 refused requests. All 210 retained B hashes match the census. Each retained proof object matches the original request proof byte for byte. DWARF inline call sites map every refusal to a statement and native instruction in the retained generated source.

| Application | Before refused | Memory-to-GPR read | Other native operation | After new loads |
|---|---:|---:|---:|---:|
| bcc | 2 | 2 | 0 | 0 |
| cilium | 29 | 24 | 5 | 0 |
| otel | 6 | 4 | 2 | 0 |
| tetragon | 46 | 46 | 0 | 0 |
| tracee | 127 | 92 | 35 | 0 |
| Total | 210 | 168 | 42 | 0 |

The 42 other operations comprise 33 stores (Tracee), three comparisons (OTel 1, Tracee 2), and six register divisions (Cilium 5, OTel 1). inventory.tsv names each request, refusing B index, native operation, source line, and status. These categories describe the native operation corresponding to the refusing B; a B load can occur inside a native operation other than a native load.

## Fault-recovery evidence

At source commit 4835fb29d4, native_link/src/x86.rs:1859 emits load sites only for kernel mode. x86_load_sites at line 1875 marks every memory-reading instruction with a GPR destination except RSP; this rule is broader than inlined probe-read helpers. native_link/src/main.rs:616 writes each entry as load_site in native-link-abi-v2. kinsn/module/x86/bpf_x86_native_lab.c:313-338 emits EX_TYPE_BPF with the instruction length and destination register, clearing that destination and continuing after a fault. This is existing source behavior; this task changes no kernel, module, P, or compiler.

The 168 native memory-to-GPR reads match the source rule. The retained native and proof ELF objects for all 210 requests contain zero __ex_table sections. Their original generated directories retain zero ABI sideband files. Actual installed exception entries cannot therefore be counted from those objects alone: confirmed retained fault entries 0; confirmed plain-load entries 0; retained-sideband classification pending for all 168 read sites. Absence of __ex_table in a proof object does not establish absence of runtime recovery.

post-9830Es: refused at B6697, R1 invalid mem access 'scalar', 1760 instructions processed. The instruction comes from P 0x1f7, mov edx,DWORD PTR [rcx]. B6689-6697 form a scalar address, branch on its sign and an unspecified recovery bit, and retain a direct u32 read on the success arm. The short register/branch window is retained in post-9830Es-window.txt. A helper representation for a confirmed recoverable read must preserve its width, destination, and fault continuation.

## Artifacts and next step

Raw data: /workspaces/kprog-raw/xexload/{audit.py,audit.log,vlog-summary.tsv,inventory.json,inventory.tsv,counts.json,post-9830Es-window.txt}. vlog-summary.tsv was generated first with coordinator/tools/vlog.py for each retained log. Baseline loads used verification-tool commit 7af777daa2130dff6b77289e410a0e3e1cdbb473; inventory.json records every generation source commit and B hash. This task generated and loaded zero new B.

Next session: start from inventory.tsv and the read rule in kprog/x86/native_lab/native_link/src/x86.rs:1875, ABI writer main.rs:616, and recovery macros kprog/x86/x86_sim_local_bpf.h:1634-1695. Reconstruct or retain exact kernel-mode load-site facts for the 168 native read sites without changing P, then carry those facts into proof generation and represent confirmed recoverable scalar reads by the same-width bpf_probe_read_kernel helper. Preserve typed pointer reads and the native destination/fault continuation. The 42 other native operations need their own corresponding diagnosis. Generate changed B in the task worktree and load each affected request once; no retained B needs reconfirmation.

Session boundary: the census correspondence and recovery-provenance diagnosis are complete. Implementation and new per-program loads remain next.
