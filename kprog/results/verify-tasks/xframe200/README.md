# xframe200 native copy continuation

Candidate `563cb3f094` retains the native copy and CMP flags and expresses the unsigned latch as `8*j+16 <= captured_count`. It builds on `9ec115ce3b`, which restores the predecessor candidate on master `93d16b2012`. Fifteen focused tests pass, including count-mask enumeration and uint32 boundary positions.

B at `b6e8daf711` was refused at B38766/P0x155b after 16,777,217 processed instructions, with frame480+0 and rounded call chain480. It was compared using bsame and loaded once under an indexed claim. B at `e29f6e9d57` keeps its earlier refusal at B39132 after16,777,217 instructions, frame488+0 and rounded512. The retained capture identifies B31409/P0x13f6 with218 visits and R1=0/1. `instruction-evidence.json` records the instruction mappings and existing verdicts.

Tetragon named0/33 before and0/33 on landed source; Tracee named0/19 before and0/19 on landed source. The new candidate generation/conditional first-load pipeline1754301 is running. `result.md` records generation PID1754302, output paths, expected finish, worktree TTL, and exact continuation.
