# Exported memset and ordinary-move proof migration
13 proof commits pushed; 12 changed modules pass focused or closure checks. Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.
Per-application proof inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are proof declaration counts, not program acceptance counts.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; new complete obligations 0/0/0. M5 remains open.
M6: 662/662 retired paths absent; 1240/1240 frozen files byte-identical; 140 canonical C headers retained. Additional removals 0; prior cleanup-log.md:393 entries apply.
Both retired arm_source assignments were removed by generator commit 9131b9adbce05ec9b8960ed2d669af5231788628 in kprog/arm64/arm64_sim_local_bpf.h. Each current Prefix.body_source/tag_source/execute and corresponding Guard.branch_source/execute proves the replacement export. declaration-audit.json preserves the original statements, proof-removal commits, generator-removal commit and exact replacement declaration names. The two original identities are retired source statements; no constructed old assignment is asserted.
The original Arm64MemsetSource and Arm64ProgramEntryOrdinaryMovePath failures and their direct dependents pass. Closure10 covers 100 targets, exits 1, and exposes Arm64MemsetStackSetup with 86 error lines cascading from its source extractor. Full lake build and make check have not started. No background jobs remain running.
Exact next step: migrate kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetStackSetup.lean, starting at parts (line66) and math0's hard-coded Arm64Program.s_kprog_arm64_program_memset_8 reference. /workspaces/kprog-raw/formal124/inspect-setup.log proves the extractor reaches loop/body/offset/offsetParts and first fails at math0 because that exported chunk is no longer Ssequence. Select the current actual source branch; keep the current source semantics and original operation premises. Then propagate the 172-step start through its composed entry theorem (the log shows 172+86 versus the former count), compile that module and its direct dependents, and rerun closure10.sh with new log names. Once closure passes, launch /workspaces/kprog-raw/formal124/full.sh detached and record its PID; collect full.rc, check.rc and full-source.txt after it ends.
Start from kprog/formal/results/m5-m6-formal124-20261205/module-checks.json, declaration-audit.json, tag-loop-source-audit.json, closure10.sh and closure10.log.gz; raw logs and diagnostics are at /workspaces/kprog-raw/formal124/.
Tag-loop source selection: result34/pointer1 is the original stw_index loop; result36/pointer2 is the crossing stw_last loop. Commit8b706909 checked the latter in isolation; commit8ab1507916 corrected the selector to the former and kept the original first-loop premises. inspect-loads.log retains actual exported argument identities.
All task proof changes are committed; unrelated dirty paths including results/m5-cilium-caller-export/packaging.json remain preserved.
Proof commits:
491088a771d4ca63e496dedce986b8b336ce0dc6 Account for the current scalar-reader steps in memset entry
71b47f2c2223ab033c3f27e70cf034f4710b9322 Account for the current ordinary-move call steps
0eb822f93fdffe5abf24630ba7ef2e6f84344e40 Propagate current exported transition counts through Arm64MemsetInputs
35a44d5d995811b6051d7757f88b33f50353d5b5 Propagate current exported transition counts through Arm64ProgramEntryOrdinaryMoveNative
3364a35991e9742ccb4c4656121a7f02083a5dde Align Arm64MemsetStart with current exported transition counts
98bc93ac08c2aaee18a2addf2739951a431b9e79 Align Arm64ProgramEntryConstantMovNative with current exported transition counts
83d3e7a4eadd5850614aac6db79434ff5e8acf30 Align Arm64ProgramEntryRepeatMovNative with current exported transition counts
af6e6665220accacc2249f7fb81e1445fe65eb30 Track the current exported memset byte-store temporary
8b706909fa4545299e249228b1ae59d52d2b9010 Track current exported memset tag-word temporaries
8ab1507916fed426082caad4a9cc11ab1db76d2a Select the current first memset tag loop by its exported result
01eab0630df8ced51aafc47f93babbccfc906880 Track the current first memset tag-header temporary
28e5960b953a0de88df941efa00eee8cfab1a32a Track the current memset width-selection temporary
36ec538dcc143c9c5ba6240e2b3789d6ecd06447 Compose memset stack writes with current exported temporaries
