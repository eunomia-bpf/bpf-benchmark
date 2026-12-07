Tracee post-xKDiTz: fixed native stack-coordinate lowering

Candidate production commits:
5de4185e9b Retain arm64 copy and comparison interval prerequisites (91 additions, 50 deletions).
b34d05a420 Preserve constant arm64 stack coordinates through immediate arithmetic (26 production lines; 52 test lines; one authorization row).
These restore bfdb28e6ee and f32a8cd8d1 and add exact-coordinate lowering on current master. Full-width non-flag-setting immediate add/sub from a proven constant stack alias writes the corresponding STACK coordinate directly. Native bits and NZCV are preserved; unknown, narrow, flag-setting, relocated and SP-destination operations retain their handlers. Three focused tests pass. The rendered post-xKDiTz source contains 87 direct coordinate operations.

The completed f32a8cd8d1 capture retains 567,781 instruction records over 13,654 instructions. Its hottest recorded B53075-B53077 have 321 visits near the native copy region P0x4934-P0x496c. Live copy-exit operands at B53080/B53081 include map offsets 0..16383 (bufs value size 32768) and copied scalar length 0 or 0..4094. Shared helper entry B64859 has 29 captured visits: R1 selects the numeric-SP storage at fp-16 or tag storage at fp-184; R2 includes 0 and tag 11; R3 selects numeric read mode 0 or fixed tag slots. P0x4d28 (add x1, sp, #0x50) calls the helper nine times in this capture. The new lowering resolves its coordinate to entry_SP-208. Fixed native stp sites P0x4df4 onward account for tag-update calls. These are captured rotating-buffer observations, not a full-run histogram or independent whole-program liveness proof. Instruction/BTF evidence, operand samples and capture identity are retained.

Prior B at f32a8cd8d1 remains refused at B41179 / P0x3780 after 16,777,217 processed instructions, with 392-byte checker stack. Earlier accepted requests are retained without generation or load. The previous diagnostic server 1425641 and collector 1425642 have exited; the prior collection stopped its server.

Counts before -> currently recorded after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. No other application was generated or loaded.

Pipeline stage: generation. Source and verification-tool commit: b34d05a420b5233515d7fe0bbb2236f8a7f9e05c.
Generation is detached. Generator PID 1434916; HTTP transfer server PID 1434915; collector/dispatch PID 1436128. Raw output: /workspaces/kprog-raw/agenerr160/. Generation began about 10:41Z; estimated generation/load completion about 10:56Z, based on the previous 697-second generation. The session ends under the no-wait rule.

NEXT: the detached resume.py finishes generation, dispatch.py compares using bsame.py and claims using vindex.py, and loads only a changed B with a newly reserved claim. It collects and indexes that single result, lands the worktree on named acceptance, otherwise saves and drops it, stops its server, and updates this receipt. Read pipeline-state.json, records.json and verdict-summary.txt after completion; if pipeline-error, resume only the missing step, preserving existing claims and verdicts. No external blocker is established.
