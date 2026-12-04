# OTel private tag-word frame repair

Production `6c84a006e66f33926369ad9b6a50df5bef847538` is landed and pushed. `9f2f33a56d282c4cbc7e2659a4ff01075d255b97` limits the freeze record to the changed source. The task worktree was removed. Production code: +16/-6 lines. The final freeze-record delta is +1 line.

Selected requests: OTel 0/1 -> 1/1 accepted; Tracee 4/4 -> 4/4 accepted. BCC, Cilium, Katran and Tetragon have zero selected requests. Full application counts remain with the coordinator census. Application-counts.tsv records the selected population.

## Introducing source pair

The retained bisect identifies `8630a1ba4411dd849634d7c1273acc39a5e84c66`, Retain private tag-word values through x86 specialization. Its adjacent parent `a1bcdc1ce600187b8c2e209b738e623dadc8ff9d` accepts post-PGLO7u after 108701 instructions with a 488-byte stack. B at 8630a1ba44 is refused at B1: invalid write to stack R10 off=-528 size=8, after 2 instructions. Bisect-result.json records all six source points and their indexed or first-load verdicts. Earlier B at 10bc606d7d keeps its recorded acceptance; B at 252f7ed982 keeps its recorded refusal.

The continued worktree base was 92f8776cb8. Its post-PGLO7u B was refused at B1, offset -528. The captured frame-inspect B compares canonically identical to that base B and retains its verdict. Direct lifetime reuse and narrowing compiler locals both retained the 528-byte frame; frame-preflight.json records those generation-only observations.

## Repair and first loads

The compiler keeps its existing scalar and fused-copy tag representations when their compiled frames fit. When both exceed 512 bytes, it retains the same private tag words in volatile storage. This changes compiler-private storage and preserves values, native operations, branches and faults. Design basis: design.md step 2 specializes the faithful interpreter to P, compiles B and gives it to the stock verifier.

| Request | Frame choices | Verdict | Processed | Checker stack |
|---|---|---|---:|---:|
| post-PGLO7u | 528, 528, 488 | accepted | 98639 | 488 |
| post-GGEWu5 | 600, 504 | accepted | 6541653 | 504 |
| post-lWi6aF | 432 | accepted | 16513195 | 432 |
| post-q5UtGl | 720, 480 | accepted | 3648307 | 472 |
| post-rPCXXl | 480 | accepted | 966526 | 480 |

All five final B differ from the retained comparison objects and received one claimed first load each. Each verdict was added to the shared index. All five native proof objects are byte-identical to their retained predecessors. Python syntax and whitespace checks pass. The checker, kernel, loader and native P have zero task changes. No performance run occurred.

Programs.json records each B, context, generation source and compiler hashes, native equality, comparisons, verdict, log and verification-tool identity. The generated candidate source is c526e6518609dd6306ac73b324440a720d469ff0. The tested active compiler sources are byte-identical after landing; source-check.json records their hashes. The shared packet compiler used by generation has SHA-256 b854f32bb0ef6e253a3f1c2c0c02056641de00049b6df7336ffbacbc0ed36d8f and includes the landed packet-guard change 54a1460a20. Raw B and generation records remain in /workspaces/kprog-raw/xregress9/tag-storage/ and tag-cohort/. The verification identities retain the exact source commit and all loader/kernel hashes; hashes agree before and after each load batch.

Landing preserved concurrent freeze rows and resolved only append conflicts in freeze-open.tsv. The final source patch, landing log and commit mapping are retained here. Raw bisect, generation and index operations remain under /workspaces/kprog-raw/xregress9/.

## Next step

The coordinator census can adopt these five accepted B and indexed contexts from programs.json. Start from kprog/results/verify-tasks/xregress9/programs.json and application-counts.tsv. No task blocker or running background job remains. Compiler intermediates are under /var/tmp/kprog-tmp/xregress9/ and may be removed after this receipt.
