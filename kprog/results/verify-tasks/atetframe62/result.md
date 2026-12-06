Completed the candidate-verdict step; no production changes landed.
901d3db252 — Reconstruct finite spill values along their defining branch paths (saved candidate).
8b924458dc — Check finite spill reconstruction across branches and loops (saved candidate).
8630d60224 — Keep the machine-document terminator outside specialized blocks (saved candidate source).
Tetragon representatives 0/2 -> 0/2; named frame group 0/16 -> 0/16. Other applications: zero generation and zero loads.
B at 8630d60224 refused: post-JJoagQ processed 162942, B692728, P0x3e0; post-BZEDvA processed 2775142, B681589, P0xf0. Verify commit c65d03ba6587a59916d4e33853e8757c12664b10. Both loads were completed and indexed by atetframe61; this task performed zero loads.
Measured causes: the X22-based native store reaches a scalar address; the X23 32-bit comparison reaches a pointer-typed shift. BTF and native proof disassembly mappings are in refusal-evidence.json.
Saved and dropped atetframe60 at 00:45:55Z: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe60-20261206T004555Z. Stopped HTTP PID 168935 after exact command-line check. Generation and finish drivers exited; no pending jobs.
Next: restore saved 8630d60224 in a fresh task worktree; trace X22 at P0x3e0 and X23 at P0xf0 through lowering, preserve P semantics, then compare any changed B before claiming and loading it once. Both recorded type refusals block landing. No infrastructure blocker.
