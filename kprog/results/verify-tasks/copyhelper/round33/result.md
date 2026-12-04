# Native nonstack comparison reads

Candidate f53ba52791 restores candidate32.patch and uses the existing source-layout must-nonstack fact to select raw register values for native comparison left operands. It also applies that read selection inside the inherited proven nonstack access regions. Native comparisons, NZCV flags, pointer identity and memory/fault observations retain their original meaning. Follow-up 7d5af70232 restricts register-number parsing to numbered registers; zero-register comparisons retain their materialized read path. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code.

The cumulative candidate changes three production files with 59 additions and 26 deletions; this session adds 12 lines and removes 1 relative to candidate32. Focused scope and code-size self-review, Python compilation and git diff --check passed. Observable comparisons passed: 6510 register-read cases, 42240 load-routing cases, 25056 metadata/payload/fault cases and 69264 access-dispatch cases. These host cases cover the named transformations and establish no new whole-interpreter proof.

Only post-BGQq50 and post-H1lcV9 lacked retained acceptance and were generated. Both differed from their most recent retained executable B according to bsame.py. Both had an index miss and an atomic claim. Each changed B received one stock-checker load on Spark1 and its refusal was durably indexed. The second package initially stopped at the guest runner's existing-output marker before any program load; its first program load then ran in a separate verdict directory. The pre-load output is retained. No request was reloaded.

Generated source commit: f53ba52791. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. The zero-register parsing follow-up was committed after generation; these verdicts belong to f53ba52791. Package, guest and loader identities are attached.

- post-BGQq50: refused at B18225, native 0x2840 (ldr x25, [x13]), processed 16777217, stack depth 424.
- post-H1lcV9: refused at B15885, native 0x258c (ldr x9, [x8]), processed 16777217, stack depth 208. The innermost source location is arm64_sim_bpf_probe_load_into at arm64_sim_local_bpf.h:1410.

These are processing-limit refusals. No genuine source-semantic rejection was established. Every earlier verdict remains attached to its B and generating commit. Nearest generated-source mappings are identified explicitly in evidence33.json.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

No acceptance gain occurred, so production was not landed. wt.sh drop saved both candidate commits at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper33-20261204T191355Z and removed the worktree. Raw outputs and B remain at /workspaces/kprog-raw/copyhelper33.

Next step: restore candidate33.patch in a new task worktree and inspect the native load dispatch at post-BGQq50 0x2840 and post-H1lcV9 0x258c. incoming33.json proves x13 and x8 respectively are must-nonstack and have no arena payload. Start from evidence33.json, instruction33-mapping.txt, incoming33.json and Arm64RangeProvenance.append_access_range, then follow the earlier specialized access arms that return before the generic nonstack marker selection. Keep source reads and recovered-fault observations intact while carrying these facts into their existing dispatch. Generate only the two requests if still refused, compare retained B and claim/load each changed B once.

Generation, first loads, collection and index updates completed. No task background jobs remain. This task's compiler intermediates were removed after extracting the evidence.
