# x86 emitted-frame measurement

Candidate source 2fba750ce3 completed post-0s9h2j generation at 2026-12-05T22:07:26Z, exit 0, in 1400.8 seconds. Its generation record has matching starting and ending source identities. The candidate comprises production commits 93e048f409, 13c8580951 and 2fba750ce3; they remain unlanded. The predecessor recorded nine focused tests passing; unit-tests.log retains those results.

The bytecode comparison against retained xframe67 reports different executable/relocation contents. The retained B has an 880-byte frame and 896-byte rounded chain. The new B has one function, an 808-byte frame and an 832-byte rounded chain: decreases of 72 and 64 bytes respectively. Bytecode instruction 14 in kprobe/trusted stores r0 at r10-808 (opcode 0x7b). frames.json records both object paths and the call-chain measurements. The chain remains above the task's 512-byte load condition. This session makes zero claims and zero checker loads and records no new checker verdict. Each earlier verdict stays with its B and generating commit.

The generated frame-choice record has frames 856, 856 and 808 bytes; materialized tag-word storage selects the 808-byte form. The separate retained-MIR diagnostic completed with exit 0 and measured 792 bytes, rounded 800, removing 22 comparison-result spills. That diagnostic and the emitted-bytecode measurement retain their separate source artifacts and results.

The emitted packed MIR retains 101 eight-byte, aligned-eight cells: 30 ordinary cells and 71 spill cells. They account for 808 bytes of cell storage. The largest remaining cells are all eight bytes. Ordinary cells 213 and 212 have 31,579 and 29,368 references. Spill cells 242, 243 and 241 have 18,181, 8,230 and 7,792 references. Their first definitions are bb.742 `STD $r1, %stack.242, 0`, bb.41 `STD killed $r4, %stack.243, 0`, and bb.0 `STD killed $r1, %stack.241, 0`. instruction-evidence.json records every remaining cell's size, alignment, reference count, first/last instruction and 83 bytecode accesses at offsets -784 or deeper. This evidence identifies storage and use sites; it makes no additional claim about their source types or rewrite eligibility.

| Application | Named cohort accepted before -> after | Retained application accepted before -> after |
| --- | --- | --- |
| Tetragon | 0/33 -> 0/33 | 68/116 -> 68/116 |
| Tracee | 0/19 -> 0/19 | 132/165 -> 132/165 |

Application counts retain the predecessor's census25 records. Only post-0s9h2j was generated; post-ule59I and post-vH7E0H keep their earlier records. No census refresh occurred.

The xframe70 worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-xframe70-20261205T221018Z and removed at 22:10:18Z, within three hours. Its three candidate commits remain in the repository object store and its saved patch series. Compiler intermediates in /var/tmp/kprog-tmp/xframe70 were removed after extraction. Raw generated B, compressed MIR/source snapshots and logs remain under /workspaces/kprog-raw/xframe70/; this session's raw measurements remain under /workspaces/kprog-raw/xframe71/. No background job remains from this step.

Exact next step: restore the three saved candidate commits through wt.sh in the next task worktree. Use the retained emitted packed MIR and instruction-evidence.json to trace the source types and reaching definitions of scalar spills 242, 243 and 241, then prove whether rematerialization or lifetime reuse removes their storage without changing P. The current emitted frame needs at least 296 bytes of storage reduction (37 eight-byte cells) to reach 512 bytes. After a supported change, regenerate only post-0s9h2j, compare with the retained B, and measure the actual rounded chain; claim and load once only when changed and at most 512 bytes. A named-request acceptance permits the next refused representatives and landing. The remaining blocker is the measured 832-byte rounded frame chain.
