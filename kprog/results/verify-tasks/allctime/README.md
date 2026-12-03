# arm64 MIR object-emission diagnosis

Session 2026-12-03. Source worktree: 5739cefd1a; retained input generated
at 13f85224a129f6fa98674ac106ba3cf37ad5d07b for Tetragon post-7d0EC6.
No production change was made. The empty task worktree was dropped.

## Verifier receipt and counts

Baseline verification tool: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Existing baseline: refused, B0, invalid write to stack R10 off=-592 size=8,
processed instructions 1.

| Application / named program | Before accepted / refused | After accepted / refused |
| --- | --- | --- |
| Tetragon / post-7d0EC6 | 0 / 1 | 0 / 1 (retained verdict; zero new loads) |

Application-wide and all-program counts remain with the coordinator census.
This session emitted no completed candidate object and performed no verifier
loads. The five-program instruction/relocation comparison remains to be done.

## Observations

The ordered MIR is 115,986,839 bytes, with 56,012 machine blocks, 677,444
metadata definitions and 164 asm-goto target blocks. Every target already
carries inlineasm-br-indirect-target in the serialized MIR.

A diagnostic omitting basic-block-sections=labels ran for 372.39 s before
being stopped after profiling. Eleven of twelve sampled instruction pointers
were in LLVM metadata tuple hashing. Debug retained-node tuple !276 has
354,209 operands and occupies 3,124,024 bytes on one line.

A second diagnostic kept labels and moved the two retainedNodes tuple
definitions after their operands. Its machine body and multiset of embedded
IR lines match the original. Samples then showed metadata tracking and
metadata-map copying. A third kept labels and made those two debug tuples
distinct; it also showed metadata tracking and metadata-map copying. Their
elapsed times and explicit stop records are in evidence.json. Neither
completed object emission.

LLVM 18.1.3 sources explain the second cost: MIR parseIRConstant passes
PFS.IRSlots to parseConstantValue; LLParser::restoreParsingState copies the
entire metadata map (NumberedMetadata = Slots->MetadataNodes). The machine
body contains 69,989 textual space-at-sign occurrences, including memory
operand annotations; this is a textual occurrence count, not a parser-call
count. The evidence includes the exact upstream source excerpts.

Upstream source: https://github.com/llvm/llvm-project/tree/llvmorg-18.1.3/llvm/lib

## Continuation

Raw scripts, profiles, commands, results and stop records:
/workspaces/kprog-raw/allctime/. Compiler inputs remain under
/var/tmp/kprog-tmp/allctime/: post-7d0EC6.ordered.mir,
post-7d0EC6.reordered.mir, post-7d0EC6.distinct.mir.
These compiler intermediates live on the container layer.

Start a new task worktree and inspect kprog/verifier_shaping.py,
frame_allocation, and the llvm_parser_excerpts field in evidence.json.
First address both metadata-parser costs while preserving type/debug
information, machine instructions and relocations; the label-option
hypothesis alone is insufficient. Check a newly emitted large object,
then compare five sample programs and perform the requested fresh
per-program guest loads before landing a production change.
The limited-target-label experiment remains unrun.
Preserve the existing cohort processes.
