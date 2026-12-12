# ARM64 fixed countdown and qword-copy lowering

2026-12-12T00:18Z. Verification remains in progress. Retained acceptance stays at 277/326 verifiable requests (277/349 total); no family gain is claimed here.

The candidate follows kprog/docs/design.md: specialize the faithful interpreter without inserting checks. The fixed countdown includes its zero round; the stride-eight copy retains load-before-store order and final register/comparison state. Map-address arithmetic flag inputs use the existing numeric abstraction. Every production edit is in the detached cxa-amaploops worktree.

Candidate commits:

```text
ba19539ddcd14376ae0923acee8bee6ddd09e673 arm64: compare rendered copy bytes and final state on overlapping ranges
52efb28d5b1bda8365ca21c2cbe570181295bde5 arm64: retain W-register qword-copy comparison ordering
a1850b4ccc4c5366fc65b0fefd6830eff3846b67 arm64: preserve fixed countdown and qword-copy induction in B
```

`unit4.log` records 28 passing tests, including boundary lengths, alternate body entrances, changed strides, and rendered execution on overlapping ranges. Newly generated Cilium post-L40QZp has a retained accepted B/context match (`control-lookup.json`, task acmpfix1). It is different from the older amapidx1 control (`control-comparison.log`); no repeat load is needed.

Generation uses ARCH=arm64, KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux, and one worker. Both named requests generated successfully. The later execve_send B is byte-identical to its first candidate B in this task. The 14 filter requests have one identical native-object hash and one identical metadata hash; their rows are retained in /workspaces/kprog-raw/cxa-amaploops/filter-twins.tsv.

Raw outputs: /workspaces/kprog-raw/cxa-amaploops/. The first filter B was generated across d1697783df -> a1850b4ccc with unchanged source content; later execve_send and control B were generated at 52efb28d5b. Verification uses the unchanged shared kprog/verify at d1697783df, the retained ARM64 verify-b binary whose SHA-256 is in each context JSON, and the retained ARM64 kernel.

At this receipt, filter guest PID 147440 is loading post-5sOQk2. Its outputs are filter-verdicts2/ and filter-guest2.log. Continuation PID 148477 records that first verdict in vindex, then claims round2.tsv and runs only new B/context keys through run_guest_arm64.sh with one worker and stdin=/dev/null. Outputs are round2-verdicts/, round2-guest.log, continue.log, and loads-complete.json. The generation PIDs 146833 and 147857 have completed.

Next: read both verdicts, retain every observation, land accepted gains via wt.sh land cxa-amaploops, harvest exact twins into vindex, and remove the task's compiler scratch after use. The worktree began near 00:07Z and has a three-hour TTL. When these gains land, proceed to the saved armspill3-wip.patch family. The paper, native program inputs, verifier loader, and benchmark settings have no changes.
