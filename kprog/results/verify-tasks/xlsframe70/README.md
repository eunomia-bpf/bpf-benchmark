# xlsframe70: paired private scalar reloads

Named request: Tracee `post-LSEu4v`. Before: 0 accepted, 1 refused. After: 0 accepted, 1 refused. Application totals remain with the census.

Restored c8b3bf90fa as 7879b26224 on current master. Added a forward must-equality analysis for paired private scalar-array writes and full-width private spills. Every reaching path must keep the equality. Overlapping array writes, spill writes, address escapes, and a second function referring to the private array prevent recovery. A recovered reload reads the spill and truncates to exact low32 with ALU32 AND -1, retaining upper tag bits. There are no new predicates or source-program changes.

The retained-MIR diagnostic recovers 311 reloads. It includes bb.33451's map-offset-200 load into W9 from private spill 2311. Emitted code confirms a full-width stack read and ALU32 truncation there. Sixteen dataflow checks and four immutable-frame checks passed.

The diagnostic B differs from both xlsframe69 and xlsframe43 under bsame. Claim exited 1 (reserved), one stock-checker load recorded refusal, index add exited zero, and lookup retained that refusal. The load used verification source 1487915718. The diagnostic input is xlsframe69's retained MIR, transformed by the b3c93507af analysis; source-provenance.json records this composition.

The previous B at c8b3bf90fa was refused at B186227 / P0x10cf after 9,139 processed instructions. The new diagnostic B is refused at B691102 / bb.49252, near P0x15f1, after 11,309 processed instructions. Entry frame: 480 B; helper: 16 B; rounded chain: 512 B. Both verdicts remain recorded.

The new instruction is a u32 store through R1. Its nearest definition is the addition in bb.49157; R3 copies R9 there. R9's nearest definition is the low32 value copy in bb.48731. Instruction mapping, reaching definitions, and interval states are retained in the evidence files. The next interval investigation must establish the bound from source semantics before changing the lowering.

The pass is invoked in production x86 frame_allocation. Full production layout integration remains incomplete: the predecessor lifetime splitting, private scalar payload layout, byte-shadow selection, and discriminator selection still live in diagnostic compositions with numeric choices. This session does not claim a complete production implementation.

Full gen.py production status and final candidate disposition are appended below. No performance or paper work was performed.

Continuation xlsframe71, 2026-12-06:

Full production gen.py finished successfully. Its identity record starts at 1487915718 and ends at 7791d28193; the latter removes unused bookkeeping. The retained metadata records both content digests. The generated B differs from the paired diagnostic and from xlsframe43. Claim exit 1 reserved its first load. That load was refused at B561274 after 16,777,217 processed instructions, at the processing limit. Index add exited 0 and lookup retains the refusal. Verification source: 7791d28193. The production entry frame is 512 B and the helper is 16 B, a measured rounded chain of 544 B. The processing-limit refusal is the recorded verdict; the frame measurement is separate.

The native proof entry establishes the copy length at most 4095 at 0x1561--0x1571. Its qword cursor starts at zero, steps by eight, and uses the length comparison at 0x15a8/0x15aa. The four-byte tail copies EAX to ECX at 0x15eb and stores at 0x15f1. The diagnostic translation instead carries a cursor maximum of 4294967295 at bb.48731; bb.49157 adds it to the destination, and bb.49252 contains the refused store. interval-source-evidence.json ties these facts to the proof-object hash. The raw source object contains several native sections; the proof entry, rather than an unselected section at the same numeric address, supplies this attribution.

No acceptance gain was observed. Tracee post-LSEu4v stays 0 accepted / 1 refused. Candidates 7879b26224, 88cc73555d, b3c93507af, 1487915718 and 7791d28193 were saved with wt.sh drop under /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe70-20261206T071648Z. The task worktree was removed; these candidates were not landed. Prior indexed verdicts stay recorded.

Exact next step: restore the saved candidates in a new task worktree; generalize lifetime splitting, scalar payload layout, byte shadows and discriminator selection from the diagnostic compositions; trace the copy cursor bound through the loop exit and paired reloads. A bound-preserving transformation needs an equality or interval established on every incoming native path. Then generate through gen.py, compare to the retained diagnostic and production B plus xlsframe43, and load only a changed unindexed B once. The production processing limit and 544 B rounded chain remain open. No background job remains.
