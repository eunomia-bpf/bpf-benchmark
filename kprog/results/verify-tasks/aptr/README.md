# arm64 arena provenance and byte-copy shaping

The named Tracee cohort contains 36 requests with P. Against the original
20261203T095822Z census it changes from 0 accepted / 36 to 7 accepted / 36.
Against the newer 20261203T155038Z census (812fb9e4fc), it changes from
2 accepted / 36 to 7 accepted / 36, with zero accepted-to-refused transitions.
The newer census already accepted post-TtXbCt and post-VIIGQX.

Accepted candidates: post-1P8iCQ, post-3EoiYE, post-7wxpvs, post-Ln0D3L,
post-TtXbCt, post-VIIGQX, post-VOLYpk. The other 29 requests stay refused:
13 analysis-limit refusals, 9 compiler spill-stack refusals, 5 memory-range
refusals and 2 read-only map writes. No P-side defect is established here.

Pass 2 carries the existing external task-register object provenance and
commutative full-width scalar/pointer addition. Pass 4 expands saved-scalar
byte masks with an equivalent constant multiply and expresses the native
immediate byte-copy induction with the standard numeric iterator, retaining
sequential accesses, byte-zero exits, final registers and NZCV. Custom read
fault models keep the instruction representation. These implement design.md:
“受保护的 service 把忠实解释器 I 特化到 P”. Production net diff before landing:
+126/-27 lines in four files; no test source additions. The eight production
commits are listed in production-commits.txt with their design statements.

Final generated source is d5a6cd0b64. Eighteen requests whose rendered C is
identical retain 0bc8447380 generation records; iterator-render-comparison.json
names them. All 36 final B have bsame comparisons: 28 keep a prior verdict;
eight distinct B were loaded once in final5 on spark-9773, with two parallel
loads in one 3-GiB KVM guest. final5 accepted post-TtXbCt and refused seven.
receipt-bsame.json maps every final candidate to its retained verdict and B.
manifest.json preserves P, B, proof and log hashes with their source commits.

Verification source: kprog/verify c6db3ef927932077af2c9cbe7b9507c483d222f9;
verify_guest.py 8991e944c9c63730bac0b60e84d43ad8ffc7a415;
verify_b.cpp 270188eed92fbcc3152e253a90ba61b86371f2b1.
final5-verification-tool.json records the actual executable and driver hashes.
Kernel SHA256: 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265.
The diagnostic utility has a 512-MiB log buffer; its load flags and checker
are unchanged. diagnostic-capacity-change.json and duplicate-load-record.json
preserve the predecessor's diagnostic-buffer repeat and extra refused load.
No checker, kernel, P or timing input was changed by these production commits.

Retained semantic checks cover every 256 high-bit selection mask, 100000
arbitrary tag words, and 12289 emitted-copy/native-loop comparisons including
all byte-zero exits, full bounds, overlapping buffers and a null-map read.
The numeric iterator model preserves the same ordered integer sequence.
The native C branch and iterator model each passed those copy cases.
git diff --check passed. All generated B compiled before their comparisons.

programs.tsv gives both baseline statuses, final status, refusing B index,
processed instruction count, P instruction and source/log path. The 29 short
checker/source neighborhoods are retained in refusal-context.txt.gz. For
post-FALQqL, B4782 is r1 &= 32767 at 16777217 processed instructions;
the P source is 0xb3c: and x8, x8, #0x7fff. Its prior byte-copy control flow
and later analysis-state growth remain the next compiler problem.

Latest full census is retained at 191/325 accepted: BCC 23/23, Cilium 24/27,
Katran 1/1, OTel 5/6, Tetragon 65/114, Tracee 73/154. This task evaluates
replacement B for the named 36 only; the coordinator's census incorporates
the five additional gains and provides application totals at landed master.

Raw output: /workspaces/kprog-raw/aptr/. No generation or load is active.
The deliberately stopped refresh process tree (2383999, 2384228, 2406625,
2406634) remains stopped and was left untouched. Idle transfer servers are
2283097, 2378976 and 2546187; the retained Spark worker is 1104086.

## Saved worktree checkpoint

Production changes are saved, not landed. The first wt.sh land attempt had
a concurrent x86-definition insertion conflict. The resolved rebase preserves
both sides. A structural audit found zero changed existing Python definitions
and four added x86 definitions. All seven accepted B were then generated at
c57a0208c6 and compared bsame-identical; four refused B also matched. No
additional stock load was performed for the rebase. The five-row accepted
subset completed with status 0. The broader additional generation was ended
through its own exact process tree after seven completions; its record is
rebased5-stopped.json. All earlier outputs and logs remain retained.

The worktree was reaped at 2026-12-03T17:07:13Z before its final landing.
At the next observed Workspace check the time was 19:07:36Z and the worktree
was absent. Eight production patches and the first receipt commit are saved
under /workspaces/kprog-raw/worktrees-saved/kprog-aptr-20261203T170713Z/.
production-commits.txt lists their saved hashes; rebase-commits.json maps the
original tested commits to those saved hashes. They are not on master.
The additional post-rebase identities are in rebased-accepted-manifest.json
and all eleven comparisons are in rebased5-bsame.json. The shared-tree receipt
is committed with the required post-drop private-index helper.

Latest retained full application counts remain the 155038Z census numbers
listed above. Importing the five candidate gains requires landing their source
and comparing fresh current-master generation first. Current master advanced
in the meantime; the saved B and original checker numbers are preserved.
