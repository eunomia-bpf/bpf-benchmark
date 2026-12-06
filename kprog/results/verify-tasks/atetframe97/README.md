Arm64 Tetragon grouped stack-release first verdict

Candidate de70fd36915b0b3ef95267d4b2dcad0fcc0730eb, “Group ordered arm64 helper stack release for Tetragon”, remains saved and unlanded. Its atetframe95 pipeline completed: generation exited 0, bsame reported different against the retained atetframe86/recovery88 B, claim exited 1 (reserved), and one 16 GiB guest load was collected and durably indexed. The verification code used c65d03ba6587a59916d4e33853e8757c12664b10. Read-only lookup found the refused verdict with exactly one matching load, key 3ef738781face74c153e53f1fabe9fe93b03e5a9f610ca61b5d36a45fe7d6352. This task performed no generation, claim or guest load.

For post-JJoagQ, the stock checker refused B50989 after 5937 processed instructions, reporting stack 512 bytes and an 8-byte write at frame offset -520. B50988 defines R2 as zero; B50989 stores it at that offset. The nearest BTF line is B50976, generated line 3701, ARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_454). Reconstruction from the candidate source and retained native proof matches that line exactly and maps it to native P0x454, ret in filter_file_buf. Independent native disassembly confirms P0x454. B50990 and B50991 test the return continuations 0x1b0 and 0x2e0. The complete mapping check matched 3931 of 4017 generated-source BTF records; the refusal's own record matches.

The earlier B generated from 5bf92eb910 keeps its indexed processing-limit refusal at B245470 / P0x1900, 16777217 processed instructions and stack 504 bytes. The distinct B generated from de70fd3691 keeps its own frame-bound refusal described above.

| Application / task scope | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon, post-JJoagQ | 0/1 | 0/1 |
| BCC, Cilium, Katran, OTel, Tracee | No named requests | No named requests |

The other fourteen Tetragon frame-group requests retain their existing records without generation or reload. No production change landed. The temporary mapping worktree was saved and dropped; its removal is recorded in /workspaces/kprog-raw/atetframe97/worktree-drop.log. No background jobs remain from this task.

Exact next step: restore saved candidate de70fd3691 in a fresh task worktree. Trace B50989's known-zero spill through final MIR and the physical frame component at native return P0x454. Rematerialize the proved zero at its uses or shorten that component's lifetime, preserving both return continuations and the native return semantics. Generate only post-JJoagQ, compare against the retained de70fd3691 object, then claim and load only a changed, unindexed B once. Landing remains blocked by this measured frame-bound refusal.

Evidence: instruction-evidence.json contains the BTF/P mapping and encoded B50976–B50993; native-return.txt confirms the native instruction; verdict-summary.json names the indexed verdict and commits; vlog.txt contains the checker summary. Retained inputs and full logs remain under /workspaces/kprog-raw/atetframe95/. Source-reconstruction scripts and intermediate attempt logs remain under /workspaces/kprog-raw/atetframe97/.
