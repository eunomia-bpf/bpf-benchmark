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


## atetcopy5

The 16 named Tetragon requests retain a baseline of 0 accepted / 16 refused.
The latest completed result for each request is 0 accepted / 16 refused;
`continuation5-verdicts.tsv` identifies the phase, first refusal, B index and
processed-instruction count for each request. The latest completed
post-3zovZd trial is candidate11: refused at B5098, processed 29253.

The retained candidate12 source generated all 16 requests: one in
`/workspaces/kprog-raw/atetcopy/atetcopy4/candidate12/` and fifteen in
`named-rest/`. Every generation records source commit
`0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07` plus the same two-file draft,
with matching source identities at generation start and finish. The current
retained source hashes match `candidate12-sources.sha256`.
`continuation5-status.json` records B/proof digests and source identities.

At the recorded observation, candidate12 has zero verdict files. Its TCG
guest, PID 1093362, is running with an empty console log. The remaining
fifteen loads wait in wrapper PID 1120359 for this guest to finish and
post-3zovZd to be accepted. The load wrapper records verification-tool
commit `7af777daa2130dff6b77289e410a0e3e1cdbb473`; its recorded file hashes
match the shared load-tool files at this observation. Both Spark SSH
connections return `Permission denied (publickey,password)`.

Production changes landed in this step: none. The empty atetcopy5 worktree
was dropped through wt.sh. The inherited worktree and running jobs remain
in place. The saved `publish.py` is a pending collection script.

Next: collect the existing candidate12 guest result from
`atetcopy4/candidate12-verdicts/` and `atetcopy4/guest12.log`. If it accepts,
collect the existing remaining-load wrapper results from
`atetcopy4/named-rest-verdicts/`. If the guest continues without output,
restore the authorized Spark SSH path or diagnose that existing guest.
Start source work from `atetcopy4/candidate12.patch` and
`atetcopy4/candidate12-sources.sha256`; integrate it with current master in
a task worktree and generate B there before any production landing.
The compiler-range/P-side classification remains open.
