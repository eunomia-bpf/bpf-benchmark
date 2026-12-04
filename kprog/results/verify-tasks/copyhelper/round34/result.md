# Arm64 generic access classification

Candidate 9d6496ea6cd8eacf6b57b03980d01bb38d736d3b restores candidate33.patch and scopes read-source classification to the generic dispatch fallback in ARM64_SIM_L_MEM_READ_INTO. The existing direct XDP and SKB reads retain their values, metadata and recovered-fault paths. The source-classification expression is evaluated on the same base, tag and width when the generic fallback consumes it. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code.

The cumulative candidate changes three production files with 65 additions and 29 deletions. This session adds six lines and removes three relative to candidate33. Scope and code-size self-review, Python compilation and git diff --check passed. The extracted before/after access macro comparison passed 1,351,680 value and read-route cases, covering all byte-sized tags, direct ABI selections, register bases and widths used by that harness. These focused host cases establish no new whole-interpreter proof.

Only post-BGQq50 and post-H1lcV9 lacked retained acceptance in the verdict index. Both were generated. bsame.py reported different executable-section relocations for both relative to their most recent retained B. Each new B had a lookup miss and one atomic claim, received one stock-checker load on Spark1, and had its refusal durably added to the verdict index. No request was reloaded.

Generated-source commit: 9d6496ea6cd8eacf6b57b03980d01bb38d736d3b. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Package and guest identities are attached.

- post-BGQq50: refused at B10659, mapped native 0x1d14 (ldr x8, [x8]), processed 16777217, stack depth 424 B.
- post-H1lcV9: refused at B16241, mapped native 0x2638 (ldr x23, [x8]), processed 16777217, stack depth 216 B.

These are processing-limit refusals. No genuine source-semantic rejection was established. Earlier verdicts remain attached to their B and generating commits. Instruction-to-source mappings use the object's debug locations and reconstructed generated-source labels; the evidence identifies that reconstruction explicitly.

Retained named-cohort counts, before -> after:
- arm64/Tracee: 13/31 -> 13/31
- arm64/Tetragon: 0/2 -> 0/2
- x86/Tracee: 7/8 -> 7/8
- x86/Tetragon: 0/2 -> 0/2
- Total: 20/43 -> 20/43

No acceptance gain occurred, so production was not landed. wt.sh drop saved the candidate commit at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper34-20261204T193231Z and removed the worktree. Raw outputs and retained B remain at /workspaces/kprog-raw/copyhelper34.

Next step: restore candidate34.patch in a new task worktree and inspect the early ABI read branches and subsequent tag/payload classification at post-BGQq50 0x1d14 and post-H1lcV9 0x2638. Start from evidence34.json, incoming34.json, instruction34-mapping.txt, ARM64_SIM_L_MEM_READ_INTO, ARM64_SIM_L_MEM_READ_TAG_INTO and ARM64_SIM_L_MEM_PAYLOAD_INTO. The incoming x8 bases are must-nonstack and have no arena payload. Moving source classification into the fallback alone leaves both B at the processing limit; investigate which tag alternatives actually remain reachable from P before proposing further specialization. Preserve native bytes, pointer identity and recovered-fault observations. Generate only these two requests if they still lack acceptance; compare retained B and claim/load each changed B once.

Generation, first loads, collection and verdict indexing completed. No task background jobs remain. Task compiler intermediates and reconstructed generated sources were removed after retaining the instruction excerpts and source mappings.
