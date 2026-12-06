aframe143: arm64 Tracee candidate verdict and native instruction mapping

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (vfs_writev_magic_return).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations and loads in this task. Application totals remain with the coordinator census.

Candidate production commit: a29ac2f8321f962d915b2729f74561853518b971 — Select the arm64 native copy-tail sequence once.
Generation and verification source: a29ac2f8321f962d915b2729f74561853518b971.
Candidate status: saved and dropped by aframe142; absent from origin/master at f966546005762704bae9abcbd755dec4059d532b.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-aframe142-20261206T042417Z.
Production changes in this task: zero. No restore was needed to read the retained verdict and native proof.

Generation completed with exit 0 in 192.3 seconds. The generation-only address-space limit was 6,291,456 KiB (6 GiB); peak RSS was not recorded. The generated source identity remained a29ac2f8321f962d915b2729f74561853518b971 for the complete generation.
bsame result: different: rel .relkprobe/trusted sec kprobe/trusted.
aframe142 reserved the B key, loaded it once, indexed refused at 2026-12-06T04:24:17.080072+00:00, and saved and removed the worktree with exit 0.
Read-only index lookup in this task retained refused for key 44f5c7be571e4e191a411d77ae3ca71428197936ea38ee27a31f7cdbaf644b74.

First recorded refusal: B25656, `if r9 s> 0xffffffff goto pc+15`, at the processing limit.
Native mapping: P0x35f4, `add x25, x19, #0xb50`.
Processed instructions: 16,777,217 (limit 16,777,216).
Frame: 440 bytes. max_states_per_insn: 107; total_states: 1,098,660; peak_states: 14,174.
The mapping uses a unique six-record BTF source-text neighborhood matched to the aframe141 source map, identical native proof .text hashes, and direct disassembly of the candidate proof. Instruction evidence includes the encoded B instruction, BTF records, hashes, and native locations.
The retained earlier eb40d686b9 B refusal at B23925/P0x2ef8 remains recorded. The a29ac2f832 B has its own refusal at B25656/P0x35f4.

This task performed zero generation runs, claims, or loads. The retained checker log identifies the stop instruction; candidate instruction-visit counts and dynamic-offset distributions require the next diagnostic.
Raw evidence and collection script: /workspaces/kprog-raw/aframe143/.
Retained generation, B, proof, checker log, load identity, index add, and drop record: /workspaces/kprog-raw/aframe142/.
No background jobs were started in this task. Predecessor generation PID 469865 and continuation PID 471825 had exited.

Exact next step: Run the permitted rotating-state diagnostic once for this candidate B, preserving its indexed refusal; map visit counts and dynamic offset states at native P0x2f34/P0x2f38 and the stop neighborhood P0x35f4 before selecting the next lowering change. Reuse the saved a29ac2f832 candidate rather than regenerate or reconfirm this B.
Blocker: the named candidate remains refused at the processing limit. This bounded verdict-and-mapping step is complete.
