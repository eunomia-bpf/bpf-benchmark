# Tetragon call-context complexity: candidate 10

Run: 2026-12-03T03:44Z-03:50Z, x86 per-program verification.
Generator base: 694de620c9bb314224566dbc63c79e61fa249477; the uncommitted source is retained in
/workspaces/kprog-raw/worktrees-saved/kprog-xfacomplex-20261203T035045Z/uncommitted.patch and /workspaces/kprog-raw/xfacomplex/candidate10.patch.
Verification implementation: 7af777daa2130dff6b77289e410a0e3e1cdbb473; the launcher uses the shared
verify_guest.py and verify-b. Their recorded hashes agree before and after loading.
Raw generated objects, load logs and scripts: /workspaces/kprog-raw/xfacomplex/.

## Change exercised

The inherited candidate specializes native call contexts and emits per-instruction
type facts. Candidate 10 additionally uses its existing may-stack register fact
in pointer materialization and scalar register reads in
kprog/x86/x86_sim_local_bpf.h. The fallback interpreter keeps every stack possibility.
The two new B objects were generated with the task worktree's kprog/verify/gen.py.
Each was loaded once. Their native proof objects are byte-identical to candidate 9.

Design sentence followed by the candidate: kprog/docs/design.md, compilation
pipeline step 2: specialize the faithful interpreter to P, compile B, and pass B
to the stock verifier.

## Per-program results

| Request | Candidate 9 | Candidate 10 | B refusal index, 9 to 10 | Processed instructions, 9 to 10 | Stack bytes, 9 to 10 | B instruction slots, 9 to 10 |
|---|---|---|---|---|---|---|
| post-0s9h2j | refused: processed-instruction limit | refused: 65,537-jump sequence | 61316 to 7658 | 16777217 to 5912942 | 320 to 336 | 68634 to 61023 |
| post-5K7kE9 | refused: processed-instruction limit | refused: 65,537-jump sequence | 60111 to 7869 | 16777217 to 6159849 | 312 to 320 | 67320 to 60634 |

Tetragon target acceptance: 0/2 before, 0/2 after.
The retained Tetragon baseline lists 35 accepted requests in
/workspaces/kprog-raw/verify-fix-scalar20-context-20261202.
The application continuation was not run because the targets remain refused;
this step supplies no new full-application count. Other applications were not loaded.

Four host execution fixtures passed: repeated calls, nested calls, a loop and
stack memory through a callee. git diff --check passed. The worktree was dropped,
and its candidate source was saved. No production change landed.

## Refusal mapping and next step

- post-0s9h2j: B7658, native PC 0x16fa, call context (794, 2615), containing native backedges 0x16dc..0x172b, 0x16a7..0x1751.
- post-5K7kE9: B7869, native PC 0x1756, call context (882, 2707), containing native backedges 0x1738..0x1787, 0x1703..0x17ad.

Start the next task with the saved patch at /workspaces/kprog-raw/worktrees-saved/kprog-xfacomplex-20261203T035045Z/uncommitted.patch,
then inspect refusal-locations10.json, native-loops.json,
post-0s9h2j-source-lines10.json and post-5K7kE9-source-lines10.json under
/workspaces/kprog-raw/xfacomplex/. Map the two jump-sequence refusals through
their recorded call contexts and containing native loops to identify remaining
B control-flow expansion while preserving P semantics. Generate a new candidate
before another load. P-side responsibility has not been established.

The current blocker is the standard checker's jump-sequence complexity refusal.
