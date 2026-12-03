# arm64 loop-exit layout after the function linkage fix

Run: aloopexit4, 2026-12-03 04:14-04:31 UTC.
Generation base: `34bbd9c13e4ac45d430907e61fc4ac330d80118b`.
Production landed: `79355074fb32b72ca425df2d9aab6fe68a6baef1`.
The production diff changes one file, with 33 added and 6 removed lines.

| Application scope | Before accepted | Candidate accepted | Coverage |
| --- | ---: | ---: | ---: |
| Tetragon named requests | 0/16 | 1/16 | 16/16 |
| Tetragon whole application | retained baseline 49/114 | unmeasured | 16/114 |

The retained aloopexit3 result refused all 16 at function metadata validation.
With the landed static copy-helper linkage fix and this candidate, each request
reaches instruction analysis. post-EeZd6b is accepted after 3,538,959 processed
instructions, stack depth 16. Its log reports capacity 536,870,912 bytes and
required size 189,441,150 bytes. The other 15 requests stop at the existing
16,777,216 instruction-analysis limit after 16,777,217 processed instructions.
Fourteen share post-5sOQk2's B10693 refusal; post-Z9ztjU stops at B3939.
`outcomes.tsv` records every before/after verdict and B digest.
These results establish one acceptance gained and zero accepted requests lost
among the named requests. Whole-application counts come from the census.

The backend reuses the existing `prefer_loop_exit_fallthrough` function through
a direct import. It inverts a conditional and exchanges its two destinations,
preserving predicates and control-flow edges. This follows design step 2:
specialize the faithful interpreter to P, compile B, and submit B to the stock
verifier. The change applies before B loading. P and checker code are unchanged.

Three identical-input groups produced fresh B for post-5sOQk2 (295.0 seconds),
post-EeZd6b (6.7 seconds), and post-Z9ztjU (156.4 seconds). Group lineage is in
`input-groups.json` and raw gen.json files. Each of the 16 requests received
one stock-verifier load in batch001. That candidate imported the same existing
function through a symlink; the frozen-path hook declined that added symlink.
The final source directly imports `x86.whole_word_spills`, adds no file in
the frozen directory, and freshly generates post-EeZd6b for batch002. This
distinct B is accepted after 3,538,959 processed instructions. Both batches
retain their own records. The first three generation attempts stopped before
producing B because sparse-checkout source/header directories were absent;
those attempt logs remain in raw storage.

Verification uses unchanged kprog/verify commit
`7af777daa2130dff6b77289e410a0e3e1cdbb473`.
The binary is the retained utility with its existing 512 MiB log wrapper;
`verify-tool.txt` records source and binary digests. Both batches ran on
spark-9773 with kernel 7.0.0-rc2+. Their identity files record kernel Image,
native-link and guest-runner hashes. Performance remains frozen.

The focused tails show the remaining analysis paths. At post-5sOQk2 B10673,
R1 is 1 and R2 is 0; B10677-B10692 reconstruct scalar bytes from the stack
arena and the limit is reached at B10693. For post-Z9ztjU, B3895 compares R2
with 4096, B3938 stores one byte, and the limit is reached at B3939.
A P-side safety defect has not been established for any of these 15 requests.

Next: investigate simulator state growth and byte reconstruction for the two
remaining groups, starting with `post-5sOQk2-tail.txt`,
`post-Z9ztjU-tail.txt`, `kprog/arm64/arm64_sim_local_bpf.h`,
`kprog/arm64/trusted_specializer.py`, and the fresh B objects under
`/workspaces/kprog-raw/aloopexit4/gen/`. Preserve the accepted post-EeZd6b.
The earlier P-range slice remains at
`/workspaces/kprog-raw/aloopexit3/post-5sOQk2-native-range.txt`.
Raw generation, B, request groups and archives remain under
`/workspaces/kprog-raw/aloopexit4/`.
