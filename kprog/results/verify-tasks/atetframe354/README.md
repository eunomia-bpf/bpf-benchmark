# post-JJoagQ captured loop-head differences

Named arm64 Tetragon requests: 0/1 accepted before, 0/1 after. The existing B generated at 8a2ee35673 remains refused at the processing limit: 16,777,217 processed instructions, B17576/P0x1918. Direct frame 368 B, rounded chain 384 B. No request was regenerated, no verdict load was repeated, and no diagnostic capture was repeated.

The already queued atetframe352 capture arrived as /workspaces/kprog-raw/atetframe352/atetframe352-diagnostic-result.tar.gz. Its retained buffer contains 1,362,626 instruction records. The existing analyze.py was run once. The three most visited negative-jump targets are:

| B head | Native association | Captured visits | Differing printed values |
| --- | --- | ---: | --- |
| 17142 | P0x18fc | 1,483 | R1 map identities, R2 map selector, R3/R5 scalar intervals, R4 0/1; fp-64, fp-184, fp-216, fp-264 |
| 27670 | Neighboring iterator records at P0x1a30; exact head has no matching source line | 1,476 | R0 return/ref identities and R7 scalar identities/intervals; fp-232, fp-184, fp-224, fp-264, fp-352 |
| 7931 | P0x1544 | 1,152 | R2 scalar identities/intervals and fp-232 scalar identities/intervals |

These are captured backward-jump targets ranked by visits; backward layout jumps also reach shared code. B17142 is the shared map-lookup setup at P0x18fc. loop-head-evidence.json preserves every printed differing value and its visit count, including annotation omissions.

At B17142, fp-264 has 288 distinct printed values: 287 numeric constants from 0 through 4096, all multiples of four, plus a scalar interval 0..1023. Bytecode CFG tracing of the eight bytes fp-264..fp-257 visits 1,977 instructions before their first direct access. All twelve first accesses overwrite the slot: B7752/8017/8423/8649 at P0x1548 and B17747/17781/18156/18190/18691/18845/18936/19053 at P0x1920. There is no first direct read or exit before overwrite. The two intervening calls are map lookup helpers at B17152 and B17362. Adjacent frame-address construction does not take fp-264's address. Across the program, adjacent frame-address roots are fp-184, fp-176 and fp-192; every copy of the frame pointer has such an adjacent immediate addition.

This identifies persistent physical-slot distinctions at the busiest captured target. The direct-access analysis does not establish indirect pointer aliases or callee memory effects. The exact MIR spill object and the native value represented by this physical slot remain to be mapped before changing its lifetime. No source-level value or NZCV was changed.

The task worktree restored the candidate prerequisites onto current master and combined the existing immutable-data lookup work with the candidate source-state arguments. This restoration was saved and dropped; no production change was committed or landed. drop.log under the raw task directory names the saved patch. The completed transfer server PID 1809448 was stopped. No task background job remains.

Next: restore the saved candidate in a fresh task worktree; retain the generated MIR/frame-layout intermediate and map physical fp-264 to its MIR object. Resolve its indirect-access/call effects, then end that private lifetime before the P0x18fc shared target when the compiler liveness facts establish it. Check focused lifetime semantics, generate only post-JJoagQ, compare against the retained B with bsame.py, claim a changed B, and load it once when its rounded chain is at most 512 B. Land on a named-request gain; otherwise preserve its verdict and save/drop the candidate.
