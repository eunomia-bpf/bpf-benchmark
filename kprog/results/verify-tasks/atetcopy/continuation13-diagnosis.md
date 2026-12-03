## atetcopy13

This step reconstructs the arm64 generator at 47ed5dbfbd plus the current
copy-offset candidate, then advances the reconstruction by e2acbd78ac.
The task worktree starts at d3fa38a701; the committed diagnostic patches and
source hashes identify the reconstructed source separately from that HEAD.
Both attempts use kprog/verify 7af777daa2130dff6b77289e410a0e3e1cdbb473
and a separate 2-vCPU, 2-GiB Spark1 KVM guest with kernel 7.0.0-rc2+.

The first fresh B records a load error before checker instruction analysis:
`source proof subprogram section holds several functions`. The second fresh
B includes e2acbd78ac's static byte-copy linkage and reaches the checker.
It is refused at the analysis limit: 16,777,217 processed instructions,
last logged B5616, stack 472+0, max_states_per_insn 82, total_states 734591,
peak_states 1104. B5613-B5615 obtain a nonnull map-value pointer and add
fixed offset 24312; the next logged instruction is B5616. The refusal is
the analysis limit, not a memory-access diagnostic. The final 38 log lines
retain the register and branch evidence. Both P proof hashes remain
036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.

The retained accepted candidate12 generation records source commit
0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07 plus its two-file patch.
47ed5dbfbd is its later receipt commit. Thus the task's stated accepted
source base needs this distinction. The analysis-limit refusal already
occurs at e2acbd78ac, before loop-layout commit 79355074fb and the later
long-branch and comparison commits. The first introducing change remains
unidentified. Between the actual accepted source and 47ed5dbfbd, arm64 has
three commits: e578d1ec88, 7781c68d58 and ab681a116d.

Named Tetragon baseline: 0 accepted / 16 refused. This step: 0 accepted /
1 refused / 15 not loaded, plus the separate pre-checker load-error attempt
for post-3zovZd. The retained candidate12 result remains 16 accepted /
0 refused in its own run. Application-wide totals come from the census.
No P-side classification is assigned. No production change is landed.
Both own guests powered down; inherited guests remain untouched.

Next: bisect the actual 0a27d3ffa0..47ed5dbfbd interval, beginning with
e578d1ec88 and the original candidate12 integration. Start from the retained
atetcopy4/candidate12.patch, continuation6-artifacts.json and the new
continuation13-artifacts.json. Keep candidate transformations explicit
across comparisons; continuation13-candidate-relative-e2.patch and the
base47/e2 worktree patches reproduce this step. Preserve the scalar-read
subprogram boundary and the native ADDS sign predicate when needed at the
newer points. Generate changed post-3zovZd B once per source point and load
once, then cover the other fifteen after the representative accepts.
Raw output: /workspaces/kprog-raw/atetcopy/continuation13/.
