xtetlimit74: full-count subtraction and masked advance

Restoration bd0059156a retains the indexed candidate from xtetlimit73. Candidate e9d4d65fb2 adds a guarded lowering for the contiguous P0x2379..P0x2384 sequence. The full original count is subtracted four times from the unsigned accumulator; the separate masked advance is 4*(count&7). The final native ADD and its flags remain ordinary lowering. The source CFG, distinct low-word registers, scalar tags, and flag effects are checked before selection. Design: compilation pipeline step 2 specializes the faithful interpreter I to P before ordinary static checking. proof.md and native-premises.json retain the argument and the image-bound effects.

Validation passed 19 recognizer-premise checks and 104676 modular arithmetic cases. The BPF assembly fixture compiles to four subtractions. The generated source selects the fold once. Two representatives, post-13aOPX and post-1O5BCt, were generated under the generation-only 6 GB limit. Each has 68550 instruction slots and a 504-byte frame, rounded to 512 bytes. Both differ from retained B at 9bf06ba4e8; they are canonically identical to each other, digest dac6440188e36e6ce4cc673fdc21743c2360c8b9fe1a7019bb0138e68b36701b.

The first representative claim was reserved and received its one ordinary checker load. B at e9d4d65fb2 was refused: 16777217 processed instructions, first limit-adjacent instruction B35105 (OR R1,R2), frame 504 bytes. The second representative claim was retained and reused that verdict, with zero additional loads. Its context and the complete indexed claim/add records are retained. B at 9bf06ba4e8 keeps its earlier B36454 refusal.

B35105 maps to the P0x227f source store of ESI into rsp+0x40. new-stop-evidence.json retains the BTF source rows, instruction bytes, and native mapping. The source fold at P0x2379 is selected in this candidate; the new indexed stop is earlier in the source loop. This B has had zero diagnostic captures.

Application counts: x86 Tetragon accepted 0/14 -> 0/14, refused 14/14 -> 14/14. Two requests generated; one ordinary load; one cross-request retained reuse; the other twelve keep their recorded verdicts. No acceptance gain was obtained, so the production stack is saved without landing. No application census ran.

The load used verification-tool commit 42fcceacadeccb063f960d8a1beeaca6b036c403. verify-identity.json records the launcher, guest driver and actual verify-b hashes before and after the load. They stayed unchanged. Recorded application inner-map shapes from sregen1/inner-x86 were used explicitly. Automatic shape recovery stopped before any claim because the source request log did not supply a recovered shape; load-driver-post-13aOPX.log preserves that invocation.

Exact next step: restore saved candidate e9d4d65fb2 in the next task worktree. Take the first diagnostic of its retained B, using the working xlsframe13 diagnostic runner, without an ordinary reload. Measure B35105 R1/R2 input classes and frame-cell representation at P0x227f, then change only the measured source-proven lowering. Generate the representatives, compare with bsame.py, claim/load each changed B once, and land on a named acceptance gain before covering the remaining twelve.

Blocker: processing-limit refusal at B35105. No background jobs remain. Raw output: /workspaces/kprog-raw/xtetlimit74/.

Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit74-20261206T065042Z. Task worktree removed.
