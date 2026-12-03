# Context and map argument diagnosis

This step inventories the 20 named refusals from xexload3 and records a bounded diagnosis. The retained baseline has Cilium 0/5 accepted, OTel 0/1, and Tracee 0/14. This step generated zero B objects and performed zero checker loads. After counts are not measured; application-wide counts belong to the coordinator census.

The one-line summaries in verification-records.tar.gz were obtained before reading refusal windows. Every retained B object matches the SHA-256 in xexload3/programs.tsv. Baseline loads used kprog/verify commit c6db3ef927932077af2c9cbe7b9507c483d222f9. Generation sources and native proof hashes are recorded per request in programs.tsv. The inspected source tree was d57162001f. There is no production change.

## Completed diagnosis: six modified-context refusals

post-9f2nfr, post-OiT9nK, post-Vbr8q6, post-WzkiRt, post-j33r6k and post-zfqTcT all stop at B1546, processed 2749 instructions, stack depth 120. The checker says `dereference of modified ctx ptr R1 off=40 disallowed`. The retained B path keeps the original context in R9, copies it to R3 at B1531, adds 40 at B1532, passes it through the native sign-guard branches, and dereferences R1+0 at B1546. The linked native sequence is P0x109 `lea rcx,[rax+0x28]`, P0x10d `test rcx,rcx`, P0x110 `jns 0x117`, and P0x112 `mov rcx,QWORD PTR [rcx]`. This identifies the failing translation representation: the load needs its proven offset encoded in the access while retaining the original context operand. This is not a demonstrated P-side defect.

The existing canonical_context_loads in kprog/x86/packet_bounds_ir.cpp recognizes a constant offset through context_origin and GetPointerBaseWithConstantOffset. context_origin strips tied inline-assembly identities; it does not resolve path-dependent pointer selections. This diagnosis establishes the concrete missed context-plus-40 access. The exact optimized-IR shape remains the next investigation; a PHI/select explanation has not been established.

## Helper argument inventory

The remaining requests include eight context-argument refusals and six map-argument refusals. post-8UQlcG reaches B922 with R1 coming from a kernel probe read; its linked P0x472 reloads RDI from RSP+0x38 immediately before the map lookup at P0x47a. post-l8qdMM reaches map update B5502 after a probe read; linked P0x822 reloads RDI from RSP+0xc0 before P0x82a. post-Fd6x8u reaches perf-event output B656 after a probe read; linked P0x1cf reloads RDI from RSP+0x18 before P0x1da. These three cases need the native stack-slot write and reload traced to preserve the carried pointer identity. post-4MUfKG reaches tail call B30306 with R1=0 from fp-184; linked P0x480b copies R13 to RDI before P0x4810. The point where that context became zero remains to be traced. No request is classified as a P-side defect in this step.

programs.tsv maps each refusal to the helper/load instruction. Source excerpts were rendered from the retained linked proof using the current generator and compared with baseline B debug locations; the current rendered source is correspondence evidence, not a claim that baseline source text was retained unchanged. Each source excerpt includes the linked native disassembly for independent inspection.

## Handoff

The clean task worktree was dropped after diagnosis. Raw records and scripts are in /workspaces/kprog-raw/xctxarg/. verification-records.tar.gz keeps the 20 refusal windows, source/native windows, request rows, one-line summaries, and source identities. No performance run was performed.

Next: create a fresh xctxarg worktree, start with post-9f2nfr from requests.tsv, and retain its optimized frontend/lowered IR as build products. Trace the P0x112 load through canonical_context_loads and preserve the original context plus the proven 40-byte displacement without changing the native guard. Generate the changed B and load it once. If the six related requests gain with none of their accepted results lost, land through wt.sh; continue the helper spill diagnoses in a subsequent short session.
