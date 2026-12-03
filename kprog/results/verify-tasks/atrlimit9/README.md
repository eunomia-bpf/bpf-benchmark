# Arm64 Tracee branch-range continuation

Generation used source commit `08e52a5a54b5d7d475ef9697425cbedddba98b71` including the long-branch encoding change `906d59f837076a67037cdb84d34298c50cefdb32` and comparison change `3d81644d89fcc4a68b05f972848ecc31983aff0f`. No production source changed in this step.

| Request | Retained before | This generation | Newly emitted B | New checker loads |
|---|---|---|---:|---:|
| post-BYpc61 | refused, exploration limit; atrlimit8 branch-range generation error | LLVM frontend allocation failure | 0 | 0 |
| post-JKA8lH | refused, exploration limit; atrlimit8 branch-range generation error | LLVM frontend allocation failure | 0 | 0 |
| post-tEHD9B | refused at B1132, 16,777,217 processed | retained | 0 | 0 |
| post-xKDiTz | refused at B250708, 16,777,217 processed | retained | 0 | 0 |
| post-1Pr8DN | accepted, 8,823,508 processed | retained | 0 | 0 |

Tracee's named five-request group remains 1/5 accepted before and 1/5 after. The two attempted requests remain 0/2 accepted. No new checker verdict was obtained. Application-wide counts come from the coordinator's master census.

Both fresh generation attempts used ARCH=arm64 and one generation worker, with `prlimit --as=4294967296`. Each stopped in the LLVM frontend with `LLVM ERROR: out of memory`, `Allocation failed`, and `clang frontend command failed with exit code 134`. The compiler stack includes `llvm::PromoteMemToReg`. These failures precede B emission and do not establish a P-side cause or exercise the B branch-range encoding. The generation driver exits zero while each per-request gen.json records status=error.

The retained verifier log summaries were read with vlog.py. The short register and branch excerpts for post-tEHD9B and post-xKDiTz were read from atrlimit8. Their P-side status remains unresolved. No retained B was loaded again.

The worktree's verification loader source is unchanged at commit `8991e944c9c63730bac0b60e84d43ad8ffc7a415`; gen.py is unchanged at `7af777daa2130dff6b77289e410a0e3e1cdbb473`. No verification-tool source changed. Source hashes, compiler diagnostics, generation records, request rows and command are retained under `/workspaces/kprog-raw/atrlimit9/`.

## Next step

Start from `/workspaces/kprog-raw/atrlimit9/generate.sh`, `requests.tsv`, `generation-summary.json`, and `gen/*/cache.json`. Arrange compilation resources outside the lab task's 4 GiB allowance for post-BYpc61 and post-JKA8lH, generate from a fresh task worktree, then load each newly emitted B once on a Spark stock-verifier guest. Preserve both failed attempts. Continue the other two requests from `/workspaces/kprog-raw/atrlimit8/post-tEHD9B-refusal.txt` and `post-xKDiTz-refusal.txt` after the branch-range requests have checker results.
