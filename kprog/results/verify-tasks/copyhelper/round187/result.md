Copyhelper187: destination store refusal after bounded source load

Candidate 5945a0e3ef — Retain typed copy base at its dominating initializer. Its completed pipeline exited 0. Both requests were generated from that commit and compared different from their retained round183 objects. Request post-fg2gAp was reserved, loaded once and indexed refused in round186. Request post-vGBOlO reused the same indexed refusal. Both frames are 488 B. Verification source commit is 5945a0e3ef891a03f932568520ccc16e84a93e18. This round performed zero generation, claim or load operations.

Counts before -> after (supplied snapshot, no census refresh): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. Each prior verdict remains attached to its B and source commit.

The first refusal is B12416, the qword destination store corresponding to P0x113c, with R2 scalar, after 8,990,705 processed instructions. The combined copy's BTF attribution names the region starting at P0x1138; rendered code identifies the store separately as P0x113c. The preceding source load at B11710/P0x1138 uses buffer_heap_map (4352 B) at offset [0,4088]. The retained typed base is present on that source-load path. No whole-program acceptance is claimed.

Destination evidence: P0x1100 loads rdi from [rsp+0x8], and P0x1105 adds 160. B10009 already copies a scalar destination representative; B10051 saves that scalar at fp-384, B12138 reloads it, and B12416 attempts the store. The destination tag on this path is scalar, so the copy emitter takes the ordinary decoded store branch. The current source-base proof does not establish a typed destination representative. instruction-evidence.txt and evidence.json retain the exact instruction evidence and source mapping.

The measured cause is recorded. No additional production rewrite was made: deriving a destination pointer requires an all-path value and alias proof. Candidate 5945a0e3ef has no named gain and was saved and dropped with wt.sh drop copyhelper185. Saved commits and patch: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper185-20261207T023045Z/. No candidate was landed. Raw B, logs and verdict records remain under /workspaces/kprog-raw/copyhelper185/.

Exact next step: restore candidate 5945a0e3ef in a fresh task worktree; trace the destination [rsp+0x8] value from P0x32f through P0x1100, including callback and alias writes. Establish whether loss of its type is introduced by lowering. Only with all-path equality and alias evidence, preserve its existing typed representative through P0x1105 and P0x113c. Otherwise retain the semantic refusal. For a changed candidate generate only these still-refused requests, compare with bsame, and load each different reserved B once. Land only on a named gain.

Blocker: the destination value/alias proof is unresolved; no infrastructure blocker. No background jobs remain. The attribution-only rendered intermediate has been removed after retaining the instruction evidence.
