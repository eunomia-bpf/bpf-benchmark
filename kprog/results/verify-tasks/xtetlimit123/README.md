xtetlimit123: reduced the representative frame to 520 B; measured remaining frame references.

Counts: Tetragon 0/14 -> 0/14 retained landed acceptances. Other applications untouched. No checker claims or loads ran because each newly generated representative exceeded512 B. post-1O5BCt and the other twelve requests were not regenerated.

Candidate chain, committed and saved, not landed:
- bc9d86b349 Specialize live fixed-frame restores and Boolean publication together (restored a74b53fe1d).
- 2de52332b2 Read immutable frame bytes only on the scalar restore branch (restored b73b0764a8).
- ebf28cd63c Publish packed Boolean bits with unsigned subtraction (restored fd96f5ce78).
- 365cb4c107 Reuse the existing byte-read binding in fixed-frame restores (restored 054515b6e9).
- 0773aedbcf Read proved allocated frame bytes without a released-frame temporary.
- 8e66063607 Record allocated-frame read evidence for the fixed-frame lowering.
- 6db4b194e6 Publish Boolean lanes with a clear and insert expression.

The completed predecessor B at 054515b6e9 has post-13aOPX 66,577 instruction slots / 528 B frame. The predecessor's second representative was not regenerated at that commit; its older frame record belongs to the earlier candidate. The predecessor worktree was saved and dropped, retaining raw evidence.
At 0773aedbcf the closed lifetime's allocated, aligned, unchanged-slot proof permits the owned-byte read. Its post-13aOPX generation finished 18:09:09Z: 66,577 slots / 528 B. bsame against 054515b6e9 reports same cbda3eae8996067fe33f3a7a91cab01aa14533fc34f9ea98c747f8b2639089d1. The compiler already removes the general released-frame branch. The step stopped before any claim/load.
At 6db4b194e6 the equivalent clear-and-insert publication finished 18:12:09Z: 66,618 slots / 520 B. bsame against 0773aedbcf reports different executable B. The frame precheck again stopped before any claim/load. This is a frame measurement, not an ordinary checker verdict.

Focused recognition, overlap-write rejection and changed-RSP rejection pass: 30 restores and all seven required sites. Actual generic saved-cell comparisons agree in 16,128 cases; the actual general/owned byte-read macros agree in 33,280 allocated cases. Both emitted publication expressions agree for all 128 lane/value assignments.

Instruction evidence at 0773aedbcf: 60 references at -512 or deeper, including -528 at B29665/B29669/P0x1658 and B33053/B37422/B37423/P0x216d. P0x1658 is cmovb ecx,edx; its sole recorded source context proves both operands scalar.
Instruction evidence at 6db4b194e6: 94 references at -512 or deeper, 44 at -520. The latter include B29693/P0x165e (owned read of frame offset -264), B29772/P0x1685 (native full-word store), and 41 references at P0x216d, beginning B33076 (fault-load path) and B33108/B33117 (generic 32-bit load). One reference has no native source-line match. Complete exact B references and source snippets are retained in frame-native-evidence-6db4b194e6.json.

Exact next step: restore saved candidate chain through 6db4b194e6 in a fresh task worktree. Inspect the retained B33076/B33108/B33117 at P0x216d and B29693/P0x165e to identify the value live in the -520 temporary, then narrow that value's lifetime while preserving the native fault/load and saved-cell semantics. P0x1658's scalar-only CMOV is an additional measured lifetime candidate; retain false 32-bit zero extension and unchanged flags if using it. Check the changed lowering, generate only post-13aOPX first, compare with the retained 6db4b194e6 B, and load only a different B with a frame <=512 under vindex. Then cover post-1O5BCt. On named gain, generate the other twelve without a retained acceptance and land. On an ordinary refusal, retain its indexed verdict and record per-site visits against P0x1d30=978,960 / P0x2104=524,606 / P0x1cfa=522,688.

The task worktree was saved and dropped at 18:13:05Z: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit123-20261206T181305Z. The predecessor worktree was also saved and dropped. Task compiler scratch was removed after generation. All raw output remains under /workspaces/kprog-raw/xtetlimit123. No jobs remain, and no image, kernel or timing build ran. Blocker to landing: representative frame remains 520 B. No new ordinary verdict or full-run site count.

Receipts: 614ee47b7e recorded allocated-frame comparisons and the first pending generation; 4044a43c05 recorded its completed same-B frame and the next pending generation. This final receipt records both completed candidates and cleanup.
