# aframe17: first loss of auxiliary stack alias information

Checkpoint: 2026-12-03T07:27:30.072827+00:00. Production changes: zero. New verifier loads: zero.
Retained named counts: Tetragon 0/33 -> 0/33; Tracee 1/16 -> 1/16.
post-NseALb remains the accepted predecessor request. Application-wide counts
come from the coordinator census. Verification-tool commit:
c6db3ef927932077af2c9cbe7b9507c483d222f9.

## Retained checker evidence

vlog.py summarized the selected baseline logs before register-state inspection.
post-3JT6pR is refused at B0: context write at fp-592, processed 1.
post-7Jk1zZ is refused at B1172: stack write at fp-800, processed 1216.
post-JJoagQ is refused at B1052: stack write at fp-720, processed 1030.
baseline-vlog.tsv retains the summaries and checker-context.txt contains at
most 25 preceding lines at each first refusal. These verdicts were retained;
no unchanged B was loaded again.

## post-3JT6pR alias-analysis diagnosis

The live proof object has SHA-256
6b6e454e6b1056e92bc27316e9cc35bffa9731f9f682878916143b2d90b7a071,
at source e0c678616dc8a1dcefbd5347e945d01896bc792e (aframe13).
Tracing collect_layout on that object stops after the first unknown read and
first unknown payload events. Addresses below are P offsets, distinct from B indices.

1. At P+0x768, `adds x8, x24, #8` enters with x24 stack alias -248 and
   ghost=True. The resulting x8 alias is False and ghost=True. Expected affine
   stack offset for this concrete incoming alternative is -240.
2. collect_layout's generic arithmetic arm recognizes flag-writing `adds`
   for flags, but its alias transfer only handles `add` and `sub`.
   write(args[0]) therefore discards the stack alias at P+0x768.
3. At P+0x77c, `ldr x22, [x8]` has x8 alias=False and ghost=True.
   load() changes the read location to None; remember_read at source line 124
   adds None to stack_reads. This is the first unknown-read event.
4. P+0x790 copies x8 into x2. At P+0x794, `bpf_probe_read_user` has
   destination x0=-216, length w1=8, source x2 alias=False and ghost=True.
   The private-copy analysis at source line 462 sets layout_unknown=True.
   This is the first unknown-payload event, causing payload_offsets=None.
5. A second observed incoming state at P+0x768 joins stack offset -248 with
   external storage (PointerAlternatives). The same `adds` transfer discards
   its alternatives. shifted_pointer currently widens a nonzero shift of
   PointerAlternatives to None; adding `adds` to the opcode list alone does
   not establish a finite precise result for that joined state.

The generated B's 496-byte fallback payload and 62 pointer cells follow this
conservative analysis, as aframe16 recorded. This session establishes the
first loss on concrete stack-alias input; it does not establish a P-side
violation or a verifier acceptance improvement. alias-flow.json records
before/after aliases, ghost bits and constants at the relevant instructions.
diagnosis.json records both first-unknown events, their analysis states and
proof provenance. native-context.txt retains the neighboring P branches.
The diagnostic stops at the second event; it is not a completed new generation.

## Inherited generation and next step

All six inherited llc processes advanced CPU time between the initial and
final checkpoint. They remain in final code generation. Their object sizes
and exact paths are recorded in checkpoint.json. No stalled worker was found
or restarted. Source worktrees aframe13 and aframe14 remain active, with
09:15:44Z and 09:38:32Z deadlines respectively. No duplicate generation ran.
The existing transfer helper was invoked from laptop cx/aframe15; packing
reported no newly generated B. Preserve its sent/received markers.

One diagnosis step is complete. Next: start aframe18 from alias-flow.json,
diagnosis.json and analysis-source-context.txt. In a fresh task worktree,
address immediate flag-setting arithmetic's alias transfer and inspect the
joined-pointer shift before generating a changed B for post-3JT6pR. Preserve
P flags, alias alternatives and loop convergence. For the four filter requests,
continue from aframe16/active-mir-summary.json and the active MIR files:
their 516 spill bytes remain the lifetime target; payload is already compact.
As each inherited B finishes, use cx/aframe14/transfer.ps1 from cx/aframe15,
then summarize each new log with vlog.py before reading its refusal window.

The afuncm2 handoff is now present: receipt 8d2cf6b0d7b2f0eae712c35e043006d27c4da41f,
no production landed, saved patch under /workspaces/kprog-raw/afuncm2/.
Its five loads do not change this retained aframe cohort's counts.
Raw diagnosis scripts and records: /workspaces/kprog-raw/aframe17/.
No timing run, frozen-P edit or checker change was made.
