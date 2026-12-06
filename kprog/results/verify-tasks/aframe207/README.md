# aframe207: shared arm64 tag-update frontend syntax

Candidate fd92be3c11 shares the tag-update implementation in an always-inline function and captures index before tag at each call site. It follows design.md compilation pipeline step 2, specializing the faithful interpreter to P and compiling generated C into B for the stock checker. Nine predecessor commits were restored on cbdb6e4c82; candidate-chain.txt names all ten commits. The candidate was saved without landing at /workspaces/kprog-raw/worktrees-saved/kprog-aframe207-20261206T135946Z, and the task worktree was removed.

## Frontend measurement and source change

One production-flags frontend profile on a014373f18 counted 1,411,069 entry locals and 67,944,077 statement nodes. ASTContext reports 2,616,721,408 allocated bytes and 33,784 side-table bytes. RSS before entry code generation was 3,369,696 KiB. The frontend ended with an allocation failure, exit 1, after 77.08 seconds at 6,098,664 KiB peak RSS. SourceManager structure storage was 1,104 bytes after separate preprocessing. The preprocessed source has 366,962,692 bytes. Its decoded entry expands 6,052 operations and 39,450 tag updates.

The heap profile covers large allocations and pointer-hash sampling of small allocations at 1/64, including aligned allocations. Serialized sampled groups attribute 2,907.56 MiB to AST/Sema, 317.31 MiB to IR/codegen and 321.61 MiB to debug metadata. The group table reached its 4,096-group capacity; groups above 1 MiB were serialized. These sampled requested-byte estimates are separate from exact ASTContext counters and RSS. The post-parse RSS increment of 2,728,968 KiB combines local-variable IR and debug metadata. The baseline failed before module emission, so no completed baseline module exists for unique debug-node counting.

The production change places ARM64_SIM_L_TAG_SET's body at one generated-source origin in kprog/verifier_range_shaping.h. The entry calls its always-inline implementation rather than parsing the full update body at each expansion. Index and tag retain evaluation order, and constant queries evaluated after inlining retain fixed-word updates.

Focused parent/candidate checks agree on 163,840 cases at O0 and at O2, including index/tag side effects. Optimized BPF instructions agree. bsame.py reports same for executable content, relocations, data and canonical BTF types. Raw BTF lengths are 598 and 1,554 bytes; canonical types agree, with additional debug strings. The focused frontend fixture changes from 1,515 instructions / 63 allocations to 386 / 27.

## Candidate production generation

One post-5VMIVk generation used fd92be3c11 and the worktree's gen.py, with a 6,291,456 KiB address-space limit on generation. A frontend consumer observes and counts the entry AST before code generation.

| Phase | Result | Peak RSS, KiB |
|---|---|---:|
| Preprocessing | Completed, 17.34 seconds | 813604 |
| Frontend | Completed, 62.46 seconds | 4740992 |
| Optimization | Allocation failure, signal 6 | 5993580 sampled |

The candidate entry has 1,016,569 locals and 45,888,847 statement nodes, with ASTContext storage of 1,777,860,608 bytes. Entry pre-codegen RSS is 2,377,148 KiB. The AST counter decreases by 800 MiB. The post-parse RSS increment is 2,363,844 KiB.

The completed unoptimized module contains 6,969,071 entry instructions and 406,872 entry allocations. Its metadata has 384,155 DILocalVariable records, of which 384,100 belong to the entry, 841,941 DILexicalBlock records and 4,825,691 DILocation records. module-count.json preserves remaining node kinds and the instruction histogram. An additional per-scope analysis began after generation cleanup removed the module; its setup log remains in raw output.

Optimization failed in llvm::PromoteMemToReg called by llvm::SROAPass::run. Sampled optimization RSS reached 5,993,580 KiB; the monitor started after the optimizer began and sampled every 250 ms. The complete generation lasted 305.2 seconds and produced no final B. The full failure stack is in optimization-stderr.log and generation.log.

## Counts and disposition

The retained census snapshot is unchanged: bcc 23/23, cilium 28/28, katran 1/1, otel 6/13, tetragon 66/115, tracee 139/169; total 263/349. counts.tsv records before and after. No census refresh ran.

The named cohort remains Tracee 13 and OTel 7 without B. Only post-5VMIVk was generated. There were zero comparisons against retained request objects, zero index claims, zero loads and zero new checker verdicts. The focused comparison above is a unit input. Earlier accepted requests retain their records.

## Exact next step

Restore candidate-chain.txt through wt.sh in a fresh task worktree. The production frontend is now bounded; the next allocating operation is PromoteMemToReg inside SROA. Preserve the always-inline tag-update change. Reduce or partition the entry's 406,872-allocation promotion at its generated-source origin, or isolate SROA scalar replacement from promotion in separate compiler processes while preserving the same LLVM operations and BTF. The failed candidate's intermediates were removed by gen.py; do not rerun it as confirmation. A changed candidate gets its own single generation and phase record.

Once the changed pipeline is bounded, generate the eligible named 20, compare the prescribed retained refused objects with bsame.py, claim each changed B and load each reserved B once in the 16 GiB guest outside generation limits. Land on named-request gains. No background jobs remain. The immediate blocker is optimization address-space exhaustion.

Raw evidence: /workspaces/kprog-raw/aframe207. This step completes the measured-cause endpoint.
