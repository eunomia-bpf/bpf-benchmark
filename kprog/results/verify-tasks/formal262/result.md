Completed the interval-evidence endpoint for post-l8qdMM; no new production rewrite this session.
Saved candidate 7793f0223f — Retain saved REP entry-relative stack-cell candidate (14 production additions / 7 deletions, 27 test additions / 1 deletion, 1 freeze-record addition).
It carries ca5d2ea841, 54db6badc5, 1c649b5236 and e4e35099de onto current source; candidate remains unlanded.
interval-evidence.md and interval-excerpts.txt locate the high-nibble guard, partial-register result, IR identity copies and B3053-B3068.
Native guards establish byte 0x46..0x4f and exact shifted values {24,28,...,60}; recorded base 20 keeps length in [24,60].
Native CPU/finite evidence PASS: 512 cases, 20 fallthroughs, 492 exits, 256 reconstruction cases, 125 qword stores, 10 tail stores.
Copy maximum end at base 20 is arena 116; tested base 40 gives 136. Cell 24 occupies [192,200).
Focused checks PASS: MOVS 665600 (332800 overlap/alias), STOS 650, handler 67, specialization 566.
bsame: retained formal260 B is same as formal259 B, digest 6a4efde043a8f8300a1fc0f8fee7dce9686b96f78b9256de52301e1f3735504b.
vindex lookup: retained formal259 refusal, one matching load, B3891, 5849 processed, 272-byte frame. New generations 0; new loads 0.
Retained accepted cohort before -> after: OTel 1/1 -> 1/1; Tracee 4/4 -> 4/4.
Candidate cohort before -> after: OTel 1/1 -> 1/1; Tracee 3/4 -> 3/4.
Proof modules/theorems before -> after: Cilium 571/4798 -> 571/4798; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1. Lean sources unchanged.
Exact next step: preserve the original high-nibble guard's preimage interval on the byte scalar used by reconstruction; prove full-byte predicate/partial-register equivalence and keep overlap invalidation. Run focused checks, generate only post-l8qdMM, bsame/claim/load a different B once, and land only when the five-request condition holds.
Blocker to landing: saved candidate B still refused; the interval-preserving lowering has not been implemented.
make check not started because landing did not occur. All task jobs finished; no background PIDs remain.
Raw output: /workspaces/kprog-raw/formal262/. Receipt records the source hashes and exact evidence locations.
Saved candidate patches: /workspaces/kprog-raw/worktrees-saved/kprog-formal262-20261207T023626Z/; task worktree removed.
