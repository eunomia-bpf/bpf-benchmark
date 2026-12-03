# Arm64 Tracee native copy-bound diagnosis

This step follows the retained post-BYpc61 and post-JKA8lH exploration-limit
refusals. Production changes landed: zero. Newly generated B: zero.
New stock-verifier loads: zero. Retained objects were inspected without
reloading them. The source-render base is
91594c824c2cf5005447f0d231e774d7395ae17d with the saved atrlimit14 two-line
nonalias patch; source-render.patch records that input.
The kprog/verify generation driver of the retained B is
c6db3ef927932077af2c9cbe7b9507c483d222f9. No verification-tool code changed.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | two retained requests; no new loads | 0/2 | 0/2 |
| Tracee | five-request group; retained atrlimit14 verdicts | 1/5 | 1/5 |

Other applications were untested. No application census ran.
post-1Pr8DN retains its accepted verdict and was not generated or loaded.

Both retained refusals occur at B120363 after 16777217 processed instructions,
with stack depth 440, max_states_per_insn 17, total_states 830962 and
peak_states 3096. retained-summary.txt records the one-line log summaries;
input-sha256.tsv identifies the retained native/B objects and full logs.

## Native length evidence

In both requests, P0x4cb4 shifts a loaded value right by 32, P0x4cb8 adds
one to its low word, and P0x4cbc assigns w13 = w8 & 0xfff.
P0x4cc0 compares w22 against w13 and P0x4cc4 branches to P0x5000.
P0x5000 exits when w13 is zero. P0x5004..P0x5010 leave w13 unchanged;
P0x5014 assigns w10 = w13 - 1. Therefore the copy bound at P0x5018
on this path is in 0..4094. post-*-p-bound.txt contains these instructions.
This is a dynamic path fact from P.

The current copy macro requires a compile-time-true conjunction:
bound <= 4095, source tag SCALAR, and destination tag MAP_VALUE.
The retained refusing state has a bufs map-value destination and R8 in
1043..4094. That one verifier state does not establish compile-time tag
constancy throughout the generated function. The preceding receipt already
established that the outlined function is absent from both retained B objects.

## LLVM inspection

The source-only render and inspection commands are preserved in render_ir.py,
contract_ir.py and the shell launchers. contract_ir.py inserts one diagnostic
inline-assembly marker before the P0x5018 copy macro. Its six operands are
the copy bound, source tag, destination tag, and the separate
__builtin_constant_p results for their three contract predicates.
This diagnostic source is used only for LLVM inspection and is never loaded.

A debug-enabled optimized LLVM compile under RLIMIT_AS=4194304 KiB ended
with LLVM ERROR: out of memory in PromoteMemToReg. A non-debug compile under
the same virtual-address limit also ended with LLVM ERROR: out of memory.
The diagnostic was then run without the virtual-address limit while a
parent monitored the complete owned process tree against the task's
4 GiB resident-memory allowance. rss-result.json records its outcome.

The monitored non-debug diagnostic was stopped when the sampled process-tree
resident memory reached 4529700 KiB (rss-limit.json). rss-result.json records
returncode -15. It produced no complete optimized LLVM file.
The diagnostic stop is a compiler-resource result, not a verifier verdict.
The separate diagnostic with debug information was stopped before this run
to keep the processes sequential; its returncode was -15.

The code/relocation comparison found matching rodata, ABI sections and 201
relocations in each proof object, while their .text hashes differ.
native-equivalence.json records both sides. No whole-function equivalence
is inferred from the shared local copy instructions.

## Exact next step

The missing compile-time contract conjunct remains unresolved; this step
does not classify either exploration-limit refusal as P-side.
Start from contract_ir.py, source-render.patch, extract_ir.py and both
post-*-p-bound.txt files. Create a fresh task worktree at current master, compare its generator
against the recorded source base, and apply the saved nonalias patch if needed. Run the source-only marker compilation
on a resource assignment that can complete it, or use a lower-memory
LLVM inspection pipeline. The immediate output to inspect is the
copy_contract_5018 inline-assembly call and its bound/source-tag/dest-tag
SSA definitions, followed by the three constant-predicate operands.
The task's current 4 GiB memory allowance prevents that compile completing.

Use the P-derived bound 0..4094 and independently trace source and destination
provenance when simplifying the faithful lowering. Generate newly changed B
for post-BYpc61 and post-JKA8lH and load each once. Before any gain lands,
check affected accepted post-1Pr8DN. Application counts come from the census.

The task worktree was dropped with its saved nonalias input patch.
No production compiler change or new verifier verdict is claimed.
Source-only compiler products were removed after recording the evidence.
Raw records are in /workspaces/kprog-raw/atrlimit16/.
