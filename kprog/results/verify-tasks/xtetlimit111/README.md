# Tetragon closed Boolean reduction

B at bfd35e81f5 for post-13aOPX was refused after 16,777,217 processed instructions at B32255 with a 512-byte frame. post-1O5BCt reused that indexed refusal without another load. Both representatives contain 65,909 instruction slots. `predecessor-results.json` records the source and verification identities.

BTF source reconstruction matched all 2,547 generated-source records. B32255 maps to P0x1d9e, the native equality branch after CMP R12,RCX. The diagnostic captured 565,299 instruction visits across 2,351 distinct instructions; B30332–B30343 each appeared 2,351 times. P0x1d2c/P0x1d30 materializes the Boolean and publishes the packed lane. The diagnostic leaves the indexed refusal in place. Its full capture is retained compressed under `/workspaces/kprog-raw/xtetlimit111/diagnostic/full-state.log.gz`.

Candidate b56d1996ff restores the saved f068143d58/bfd35e81f5 chain on current master and derives the closed AND/OR reduction from the retained packed lanes and proved 32-bit mode copy. Publication no longer maintains a duplicate accumulator. All sixteen native lane bytes are restored at reduction. Native comparisons, modulo arithmetic and later stack reuse stay represented. The focused check passes 217 prefix/mode cases, including modes with nonzero upper 32 bits, and compares the restored sixteen bytes.

Tetragon retained landed acceptances: 0/14 before and 0/14 after. Other applications were untouched. No new candidate frame or verdict is claimed while generation runs.

The predecessor worktree was saved and dropped with wt.sh; its empty compiler scratch directories were removed. The current task worktree remains required by pipeline PID 130181, started at 2026-12-06T15:14:46Z and expected to finish around 15:20Z. Raw generation, comparisons, index claims and loads go to `/workspaces/kprog-raw/xtetlimit111/`. The generation subprocess alone has a 6 GB limit; guest loads run outside that limit.

Next: read generation.exit, frames.json, load-results-all.json and load-driver.exit; summarize actual load logs with vlog.py. Compare each new B with xtetlimit110 using bsame.py and follow the index claims already performed by load_once.py. A named acceptance permits generation of the remaining twelve refused requests and landing through wt.sh. Otherwise record the candidate's first refusal and save/drop this worktree. Finish land or drop before its three-hour TTL. Compiler scratch remains until the current generation completes. No external blocker is recorded.
