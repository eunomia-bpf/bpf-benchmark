Arm64 Tetragon post-BZEDvA verdict follow-up, 2026-12-06.

Candidate c52bd2a3750e6e8b1a4934fed90d2091b406e658 has one indexed refusal at B1348 after 5,122 processed instructions, with reached stack 512 bytes. The B differs from its retained predecessor according to bsame.py. atetframe110 performed its one load; this task read the completed pipeline and index, with zero generations, zero claims and zero loads. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. The prior B at 8ccf488284 retains its B57234 refusal after 10,220 processed instructions. Each verdict remains with its B.

BTF line 1600 maps B1348 to native P0x18c, `add x8, x20, x8, lsl #3`. P0x174 loads w8, and P0x17c branches away above 4. The native must facts identify x20 as a nonnull process_call_heap value (size 25,632) with zero offset, and x8 as scalar 0..4; its scaled index is 0..32. Native proof bytes match the earlier retained proof object exactly. instruction-evidence.json and native-operand-facts.json retain those facts.

B705 stores value tag 6 at fp-484. B1343 reloads an unrestricted u32, B1344 masks to its low byte, and B1345 admits stack tag 4. B1346 copies an unbounded scalar from R7, loaded at B696 from fp-184; B40 initialized that spill with an unrestricted scalar. B1347 loads the process_call_heap map-value pointer from fp-464, and B1348 adds these operands. This records the checker’s first refusal and the source facts for the next correction.

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 |
| BCC, Cilium, Katran, OTel, Tracee | 0 named each | 0 named each |

The other fifteen frame-group requests retain their recorded verdicts. Their generation step follows a gain and landing for post-BZEDvA. No production change landed. The candidate was saved under /workspaces/kprog-raw/worktrees-saved/kprog-atetframe110-20261206T055449Z and its worktree was removed. All raw outputs remain under /workspaces/kprog-raw/atetframe110 and /workspaces/kprog-raw/atetframe112.

Next step: Restore saved candidate c52bd2a375 in a fresh task worktree. Preserve the source-proved process_call_heap value provenance of x20 and x8 interval 0..4 at native P0x18c in the existing arithmetic lowering; generate post-BZEDvA, compare its B with the retained object using bsame.py, then claim and load only a different B once.

Related task atetframe111: its candidate 9da16c8dff extends proved lookup tags to arithmetic operands. Its separate retained post-JJoagQ refusal is B44819 after 4,929 processed instructions; the BTF statement is ARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_14bc). The post-BZEDvA arithmetic mapping and source facts are shared in coordinator/cx/atetframe111/atetframe112-handoff.md.

No running jobs and no external blocker remain. This step ends with the measured cause recorded.
