# Tetragon scan iterator state comparison

Session xfacomplex7, 2026-12-03. This step compares consecutive active outer-iterator checkpoints from the retained 16 GiB guest logs. It completes the state-diagnosis step. Generation and loading remain the next step.

| Request | Accepted before | Accepted after | Retained verdict | Last B index | Processed instructions |
|---|---:|---:|---|---:|---:|
| post-0s9h2j | 0 | 0 | instruction-analysis limit | 13433 | 16777217 |
| post-5K7kE9 | 0 | 0 | instruction-analysis limit | 13402 | 16777217 |

Tetragon named targets: 0/2 before and 0/2 after. The predecessor retains a full-application baseline of 35 accepted Tetragon requests. This step supplies no new application census. BCC, Cilium, Katran, Tracee and OTel have no new results. Each refusal is `BPF program is too large. Processed 16777217 insn`, with limit 16777216.

## Consecutive checkpoint evidence

The comparison covers every printed register and stack field in each selected pair; diagnosis.json gives the decompressed log line numbers and exact changed fields. All other printed fields in each pair compare equal.

| Request | Outer next call | Iterator depth | fp-216 scan scalar | fp-200 length lower bound | R9 map pointer fixed offset |
|---|---:|---|---|---|---|
| post-0s9h2j | B5437 | 7687 to 7688 | 7686 to 7687 | 7687 to 7688 | 7834 to 7835 |
| post-5K7kE9 | B5463 | 9424 to 9425 | 9423 to 9424 | 9424 to 9425 | 9571 to 9572 |

The remaining printed differences are the iterator result R0 id and fp-8 iterator depth. fp-200 retains upper bound 0xffffffff in both pairs. R9 retains map process_call_he, value size 25632, and a variable offset in [0,2047]. Auxiliary spilled scalars and tag cells show no other printed difference in these pairs. This comparison concerns printed state; it does not establish equality of verifier liveness or precision metadata.

The inner continuation calls B5461 and B5487 show the drained branch at depth 1 in the retained excerpt. Their active first-call checkpoints are B5447 and B5473. The outer active checkpoint is the useful place to compare successive scan positions after inner-iterator destruction. A drained analysis branch is not a runtime iteration-count measurement.

## Native dependency and branch evidence

The retained candidate3 proof objects were parsed in this task worktree. For each request, all 36 selected native instructions match the predecessor's candidate10 native-instruction evidence. native-evidence.json records the instruction operands and both proof hashes.

For post-0s9h2j, native PC 0x16cf increments RCX, 0x16d2 increments RDX, 0x16d5 compares RCX with RBP and 0x16d8 exits on equality. Native PC 0x16e0 compares RCX+RSI with RBP, 0x16e3 branches back to the increment, and 0x16ed dereferences [RDX+RSI]. B5454 increments R9; B5457 compares the incremented scan scalar R7 with the length loaded from fp-200; B5467 stores R7 into fp-216; B5468 branches on R7 < length. The retained increment window records those instructions and states.

For post-5K7kE9, the corresponding native PCs are 0x172b, 0x172e, 0x1731, 0x1734, 0x173c, 0x173f and 0x1749. B5480 increments R9, B5483 compares R7 with the length, B5493 spills R7 and B5494 branches on R7 < length.

Thus R9 is a live native data-pointer dependency, alongside the live counter and length. It is not an auxiliary bookkeeping cell. The changing lower bound in fp-200 is a branch refinement of the native length. The predecessor's length-load evidence remains at native PC 0x9ca for post-0s9h2j and 0xa26 for post-5K7kE9: the loaded value covers u32. These native dependencies explain the selected evolving B states. They do not establish that every faithful representation must be refused or that this analysis-limit refusal proves a native memory violation.

## Provenance and handoff

Task worktree base: 4588f815159d898b32560d0847ce9e826dce3700. Verification implementation of the retained loads: c6db3ef927932077af2c9cbe7b9507c483d222f9. Retained candidate generation: 36814bb768ecde6ea6aa2e63eb3e4a1ded8027de plus /workspaces/kprog-raw/xfacomplex4/candidate3.patch. Generation used verification implementation 7af777daa2130dff6b77289e410a0e3e1cdbb473. Logs remain under /workspaces/kprog-raw/xfacomplex6/verdicts16g/; this step's scripts and extracts remain under /workspaces/kprog-raw/xfacomplex7/.

Production changes: zero. No new B was generated or loaded. Native P and the checker retain their current implementations. The diagnostic-only worktree is dropped before committing this receipt through csub/commit.sh.

Next: start with diagnosis.json, native-evidence.json and evidence.txt in this receipt, then /workspaces/kprog-raw/xfacomplex4/candidate3.patch and patch-iterator.py. Develop one faithful loop representation preserving both the RCX scan and RDX data-pointer progression, full loaded u32 length, zero-length path and equality exits. Consider whether a base pointer plus the native scan offset can express the same accesses without carrying an advancing fixed pointer offset across the iterator checkpoint; it still requires the stock checker to prove every access within the map object. Validate the representation's semantics before generating both named requests and loading each changed B once in a 16 GiB guest. A counter-only state that omits the live pointer dependency is insufficient. The acceptance task remains open.
