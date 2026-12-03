# Saved candidate checkpoint

Production is not landed: the original task worktree was reaped at
2026-12-03T17:07:13Z. Eight production commits plus receipt c57a0208c6 are
saved as 0001 through 0009 patches under
/workspaces/kprog-raw/worktrees-saved/kprog-aptr-20261203T170713Z/.
The latest receipt and raw outputs preserve all instruction and checker data.

Next exact step: create a fresh task worktree with wt.sh new aptr5. Apply the
first eight saved patches in order while preserving concurrent master changes;
the first receipt is already recorded in the shared tree by this checkpoint.
Regenerate the 36 rows in /workspaces/kprog-raw/aptr/rebased5.tsv with that
worktree's gen.py, compare each against receipt-bsame.json's source_directory
B, and retain verdicts only for bsame-identical B. Load each distinct B once.
Land with wt.sh land aptr5 when the seven candidate accepts are retained and
neither of the two latest-census accepts is lost. Then import the five gains
into the coordinator census. Current master has advanced after c57a0208c6.

Candidate cohort: 2/36 latest-census accepts -> 7/36 candidate accepts;
29 refused. The initial 095822Z snapshot had 0/36 accepted. All seven accepted
B were regenerated after the resolved rebase and remain bsame-identical;
four refused B also matched. No extra stock load was required for the rebase.

After landing, post-FALQqL remains the next compiler problem: read its entry
in refusal-context.txt.gz and /workspaces/kprog-raw/aptr/post-FALQqL-iterator-refusal.txt.
Its B4782 (r1 &= 32767) reaches 16777217 processed instructions. P is
0xb3c: and x8, x8, #0x7fff. Start with append_bounded_copy in
kprog/verifier_shaping.py, native 0xb30 (add w9, w9, #1),
0xb40 (cmp w9, #20), 0xb48 (b.eq e18), and their inner copy path.
No P-side defect has been established for the 29 refusals.

All generation and loads have finished; no finish time is pending. Stopped
predecessor refresh PIDs 2383999/2384228/2406625/2406634 were left untouched.
Transfer servers 2283097/2378976/2546187 and Spark worker 1104086 were retained;
their current liveness was not rechecked after the worktree reaper event.
