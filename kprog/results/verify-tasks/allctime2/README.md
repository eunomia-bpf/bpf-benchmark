# arm64 MIR debug metadata compaction diagnosis

Session 2026-12-03. Source worktree: 5229141470. Retained ordered MIR
for Tetragon post-7d0EC6 was generated at
13f85224a129f6fa98674ac106ba3cf37ad5d07b. This session made no production
change. The clean task worktree was dropped after the diagnostic step.

## Counts

| Application / named program | Before accepted / refused | After accepted / refused |
| --- | --- | --- |
| Tetragon / post-7d0EC6 | 0 / 1 | 0 / 1 (retained verdict; zero new loads) |

Baseline verification tool: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Baseline log summary: refused, B0, invalid write to stack R10 off=-592
size=8, processed instructions 1. Application-wide counts belong to the
coordinator census. The new object has not been loaded.

## Completed diagnostic

The original 677,444 metadata definitions contain 349,271 DILocalVariable,
277,995 DILexicalBlock and 43,529 DILocation nodes. Removing subprogram
retainedNodes edges and then unreachable definitions leaves 124,405 nodes.
That compact-only probe was stopped by SIGTERM after 243.22 seconds.

A second diagnostic maps location and label scopes to their containing
subprogram while retaining each scope's source file, and interns duplicate
locations including their inlinedAt chains. This input has two scope
file/subprogram pairs; each file equals its containing subprogram's file.
The result has 12,093 definitions and 36,398 location aliases. Input size
falls from 115,986,839 to 49,057,533 bytes.

With basic-block-sections=labels retained, llc-18 emitted the large object
in 116.0269 seconds, exit 0. The object contains 244,772 B instructions,
.BTF and .BTF.ext, one func_info record and 8,533 line_info records.
The pass timing log is retained alongside this receipt.

The machine bodies are identical after resolving debug-location ids.
All nondefinition text is identical after resolving each location's file,
subprogram, line, column and inlinedAt chain. All 164 serialized
inlineasm-br-indirect-target markers remain. These are MIR checks;
five-program object instruction/relocation/BTF equality remains to be checked.
The existing five cohort llc processes were preserved.

## Exact next step

Start a fresh task worktree. Read evidence.json and the two diagnostic
scripts /workspaces/kprog-raw/allctime2/compact.py and flatten.py.
Integrate a minimal compactor into kprog/verifier_shaping.py frame_allocation
before writing the ordered MIR. Preserve nonlocal scopes and discriminators
in a general implementation; the diagnostic covers this retained input.
Compare instructions, relocations, BTF, func_info and line_info on five
sample programs generated from the same source, then load fresh candidates
per program. Land only after the requested comparisons and loads complete.

Raw scripts, commands and logs: /workspaces/kprog-raw/allctime2/.
Compiler inputs and object: /var/tmp/kprog-tmp/allctime2/post-7d0EC6.flat.mir
and post-7d0EC6.flat.o. The original input remains at
/var/tmp/kprog-tmp/allctime/post-7d0EC6.ordered.mir.
The input compaction works; production integration and acceptance checks
remain pending. There is no infrastructure blocker.
