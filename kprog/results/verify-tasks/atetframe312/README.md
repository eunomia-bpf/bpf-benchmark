atetframe312: bounded native byte-comparison iteration for post-BZEDvA.

Production candidates:
fb1c0617e9 Restore native word-copy lowering for the next bounded comparison step.
da76d1db59 Preserve bounded native byte-comparison iteration.
a769af6147 Retain native instruction positions in bounded comparison source maps.
Design: faithful ISA interpretation specialized to P, without inserted checks.
The recognized loop initializes x11 to zero, advances by one and exits on x11 > 98 before increment. Numeric iteration enumerates exactly positions 0..99 and retains ordered reads, native register writes, flags and all native exits. Alternate entries or another increment keep ordinary lowering.
Eight focused suites pass. The new suite checks 103424 native-step cases in host and numeric-iterator forms, matching all registers, flags, ordered reads and exits.

Retained evidence: B at b6576fdb1a refused after 16777217 processed instructions, B75235 / P0x1968, stack 472 B; most-visited P0x19b8, 241 visits. B at 4007a95e09 refused after 3416031 processed instructions, B123173 / P0x1b7c, stack 472 B; most-visited B123166 / P0x1b7c, 2984 visits. These bytecodes receive zero reloads here.

State: Generation and first-verdict preparation running
No new bytecode verdict yet.
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: a769af61474910f69f76bbf84c88f8a0cc50b9c1
Exact next step: Read generation, frame-chain and comparison outputs. A reserved changed bytecode receives its single Spark load; collect, index and map that result, then land on acceptance or record the measured cause and drop.
generate.pid: 1460657
prepare.pid: 1461197
completion.pid: 1462140
Expected generation finish approximately 2026-12-07T11:24Z; completion deadline 2026-12-07T11:36:55.461316+00:00
Raw outputs: /workspaces/kprog-raw/atetframe312/; transfer endpoint http://10.42.1.20:57312/.
