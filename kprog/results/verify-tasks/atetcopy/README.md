# arm64 Tetragon copy-offset continuation

The named baseline contains 16 refused requests and 0 accepted requests.
The retained probe4 per-program loads contain 16 refused requests and 0 accepted requests.
Each phase retains its own verdict and instruction count in `verdicts.tsv`.

The saved draft preserves the native comparison across a flag-preserving MOV,
recovers the signed scalar select, and expresses the two adjacent loop-index ADDs
as their exact modulo-32 affine relation. The second candidate retains that
relation through the existing tied-register opacity primitive. The arithmetic
check covers 50,070 cases including wraparound boundaries.

Native evidence for post-3zovZd is in `copy-native-evidence.json`: the length
comparison/select is at P0xae4/P0xaf0/P0xb00, and the loop-index ADDs,
comparison, MOV and branch are at P0xb4c/P0xb50/P0xb54/P0xb58/P0xb5c.
The first continuation candidate was folded back by the compiler and remained
refused at B5095: value_size=352, offset=352, access size=1.

candidate7: post-3zovZd refused, B5095, processed=25412; invalid access to map value, value_size=352 off=352 size=1.

Production changes landed: none. Classification: unresolved compiler-range investigation.
The inherited worktree reaches its three-hour TTL at approximately 03:00 UTC;
its draft was saved and the worktree was dropped with wt.sh.
Spark SSH authentication returned Permission denied; continuation loads used
one 2-vCPU, 2-GiB TCG guest on lab CPUs 18-19.

Next: resolve the remaining range loss, generate and load all 16 named requests,
then finish the application and all-program checks before landing production code.
The verification tool commit is recorded in `artifacts.json` and
`candidate6-tool-commit.txt`. Raw products and logs remain under
`/workspaces/kprog-raw/atetcopy/`.
