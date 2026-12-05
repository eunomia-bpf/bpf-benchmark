# Tracee bounded map-copy lowering

Named request: post-3EJcuD (x86 Tracee). Before: 0/1 accepted. The whole-application census remains with the coordinator.

Restored candidates 8a3bd10954 and 569132241a as bbadea72a7. Regeneration matches the retained B by bsame, preserving its indexed refusal without another load. Baseline B was refused at B120701 after 16,777,217 processed instructions.

The retained BTF line 18359 maps B120558-B120560 to native P0x3feb, the RDI+R11 byte store. MIR evidence records its packed loads and address addition. The diagnostic records 11,689 visits at each of B120558-B120563 and exact copy indices 2942..2945. Native header P0x3fd9 compares the zero-based index to the bounded count; P0x3fef advances R11 from R13 and P0x3ff2 tests the copied byte. The numeric-iterator fast path recognizes scalar sources, so map sources retain the original loop.

Candidate 95f3aaff68 adds ordered numeric iteration for the map-source/map-destination case when the existing matcher proves an iterator bound. Each byte read precedes its corresponding write; zero-byte exits, native count, next register, last byte and outgoing flags are retained. It adds no helper subprogram. This follows kprog/docs/design.md step 2, faithful interpreter specialization to C for the stock checker.

The emitted C passed 144 differential semantic cases against the native loop, including zero counts, first/middle zero bytes, complete copies and overlapping source/destination ranges. Run map-copy-check.py with the source worktree path as its first argument. The numeric-iterator contract is represented as its ordered range in this host semantic check; the per-program guest load separately checks generated B.

Candidate generation succeeded in 110.9 seconds under the generation-only 6 GiB limit. bsame reports different executable content. vindex claim reserved (exit 1); the single guest load runs outside that memory limit. Raw outputs live at /workspaces/kprog-raw/cptracee22/. Verification source and the first verdict are recorded separately when the load completes.

The candidate B at 95f3aaff68 received its indexed first verdict: refused at B120657 after 16,777,217 processed instructions, stack 464+16. Verification source is 95f3aaff688e52253fc61b602c1c551ce196589c. BTF maps B120656-B120658 to native P0x40b4, the later LEA of RSI - 1 into EAX. The named Tracee cohort remains 0/1 before and 0/1 after. Application-wide counts were not recomputed.

Disposition: preserve both candidate commits and drop the task worktree; no production landing. Next: restore bbadea72a7 and 95f3aaff68 in a fresh task worktree and capture this B once with the xlsframe13 state-log runner as a diagnostic beside its indexed refusal. Use the candidate source and retained C/BTF mapping to identify the measured remaining copy state path, then change only that proven count/map-offset operation. A changed B gets bsame comparison, claim, and one first load. This B keeps its recorded refusal.

No background jobs remain. Compiler intermediates under /var/tmp/kprog-tmp/cptracee22/ are removed after the selected C/MIR instruction evidence is saved. Raw outputs, generated B, logs, index records and semantic-test evidence remain under /workspaces/kprog-raw/cptracee22/.
