xtetlimit134: prove saved-word entry tags and specialize immutable restores.

Saved production chain, not landed:
8094ae6d47 Recover measured 512-byte Tetragon lowering candidate (nine paths, 2194 insertions, 54 deletions).
8e08ee7211 Reduce scalar intermediates at measured word-read and Boolean sites (two paths, seven insertions, five deletions).
e8b85dc464 Preserve native fault handling before narrow word-read fallback (one path, three insertions, one deletion).
a15e3aa529 Preserve reaching save tags through closed-frame restores (three paths, 32 insertions, two deletions).
66068355bb Preserve reaching entry save tags through immutable frame restores (three paths, 82 insertions, two deletions).
f2976aac94 Account for explicit atomic destinations in reaching save proof (one path, five insertions, four deletions).

The entry proof walks all predecessor paths to full-width saves, fails at an unsaved entry, unknown or overlapping writes, implicit frame operations and calls that may mutate a frame alias. Map lookup reads its key without retaining its address; all other used arguments are checked for frame aliases. Memset, memcpy and memmove require arguments with no frame alias. Atomic writes use their explicit memory destination. Cycles add no entry path. Saved word 1 has one entry writer, P0x10b5, with scalar/map-value tags 65 and 693 proof nodes. Its representation tags 9 and 6 restore tags 0 and 6 through masking by 6. Eleven additional restores qualify, including R9 at P0x1cfa. The existing immutable lifetime proof excludes later overlapping stores. Native recovery stays in place. This follows design.md's faithful interpreter sentence and precedes stock checking.

Validation: 20 entry guard cases, six CFG/helper cases, ten existing save guard cases and 2056 representation comparisons pass. A conservative atomic guard initially excluded an external locked store; f2976aac94 accounts for its exact destination and all final checks pass. One generation was interrupted before any verdict; its logs are retained separately.

Both requests generate at f2976aac94 with empty source diffs and the generation-only 6 GiB limit: post-13aOPX 101.0 seconds, post-1O5BCt 100.9 seconds. Both measure 504 frame bytes and 55283 instruction slots, versus 504 bytes and 55450 slots at 09d4c2f33e. Each B compares different from its retained prior B. post-13aOPX reserves its key and loads once outside the generation limit: refused at the processing limit, 16777217 processed instructions, first refusal B24238 / P0x1f4a (SETNE bpl), stack 504 bytes. The verdict is durably indexed. post-1O5BCt reuses that indexed refusal with zero second load. Claims: one reserved, one retained; actual loads: one; durable adds: one. verify-identity.json records the launcher, guest verifier source and binary hashes. Earlier verdicts remain attached to their B and commits.

Tetragon retained landed acceptances: 0/14 -> 0/14; measured representatives 0/2 -> 0/2. BCC, Cilium, Katran, OTel and Tracee each have 0/0 -> 0/0 named requests. The other twelve Tetragon requests were not generated because there was no named gain. No production commit landed. The worktree was saved and removed at 2026-12-06T22:59:27Z; its saved chain is /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit134-20261206T225927Z. Compiler scratch is removed, and raw B, logs, contexts, identities and evidence remain under /workspaces/kprog-raw/xtetlimit134/.

The full-run diagnostic is running as process group 552162 (vng PID 552164). Expected finish approximately 2026-12-06T23:05Z. Its outputs are /workspaces/kprog-raw/xtetlimit134/diagnostic/{histogram.json,regions.json,native-counts.tsv,full-state.log.gz}; run.sh analyzes and compresses the state log when the guest completes.

Exact next step: Read the completed diagnostic histogram and regions.json, then change the leading P-region group together in a fresh task worktree after restoring 8094ae6d47, 8e08ee7211, e8b85dc464, a15e3aa529, 66068355bb and f2976aac94. The measured terminal is SETNE bpl at P0x1f4a; its upper 56 bits are dead on every later native CFG path, as are the preserved upper bits at 22 of 23 SETCC sites. Use the measured group to select the next transformation, preserve native recovery and the 512-byte bound, regenerate only the two still-refused representatives, compare with retained f2976aac94 B, claim and load each changed reserved B once. Generate the other twelve and land only after a named gain.

Blockers: no external blocker; the remaining dependency is the running diagnostic output.
