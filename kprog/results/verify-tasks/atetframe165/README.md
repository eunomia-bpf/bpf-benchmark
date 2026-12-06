# post-BZEDvA metadata-index frame result

Candidate commit d75956a405a4152942064f39a31af7737f9a3134, "Preserve native stack indexes for arm64 metadata reads", remains unlanded. This session collected the completed generation and preparation outputs from atetframe163. Generation exited 0; preparation exited 1 after measuring a direct stack access at offset -816. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10.

For post-BZEDvA the candidate has 531,203 instruction slots and a deepest direct stack access of 816 B. The first access past the 512 B bound is B2680, a 64-bit store from r8 to r10-520, mapped by BTF line information to the native STP stack-push expansion (generated line 3611). The deepest access is B55182, a 64-bit store from r9 to r10-816, mapped to the LDRSB expansion (generated line 31361). frame-evidence.json retains the complete source records, object hash and instruction operands. The representation change was 5 added/3 removed header lines; its preceding host tests reported 16,208 cases and constant-argument LLVM checks.

bsame.py compared this candidate with the retained atetframe159 post-BZEDvA B: different in BTF, relocations, read-only data and executable code. The retained B at 8d967d155b55839fbe226cba08e6d3f8aca956ee has its processing-limit refusal at B159438/P0x1590, after 16,777,217 processed instructions, with 230,790 instruction slots and a deepest direct stack access of 512 B. That recorded verdict remains attached to that B.

The candidate frame check completed before vindex claim, so this candidate has no reserved load and no checker verdict. Guest loads this session: 0. Diagnostic captures: 0. Relay request and result for atetframe163-1 were absent. Every runtime log and generated object remains under /workspaces/kprog-raw/atetframe163/; this receipt retains the small diagnostic outputs. The static frame result is separate from the retained checker's refusal.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census. No other requests were generated or loaded.

The atetframe163 worktree was saved and dropped at 2026-12-06T11:31:28Z. Saved candidate chain and patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe163-20261206T113128Z. Candidate commit d75956a405 remains in the shared object store. This session made no production changes and created no worktree.

Exact next step: in the next authorized task worktree on current master, read the saved candidate chain and frame-evidence.json, then narrow the metadata-index representation change so that the generated post-BZEDvA frame is at most 512 B. Preserve native P semantics and all stack metadata values. Generate only post-BZEDvA; record the frame and compare against the retained B using bsame.py. A changed B within the frame bound then follows vindex claim and a single 16 GiB guest load when reserved; retained and busy claims stop without a load. The 816 B candidate's next action is compiler correction.

Blocker: candidate stack frame exceeds 512 B. Running jobs: none from this task or its predecessor pipeline. No production landing is reported.
