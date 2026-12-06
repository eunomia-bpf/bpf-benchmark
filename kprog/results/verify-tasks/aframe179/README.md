Arm64 promotion allocation and local state simplification, aframe179

The predecessor's completed promotion/O2 measurement is exit 134 (signal 6), 6,186,908 KiB peak RSS, elapsed 2:36.26, under a 6,291,456 KiB address-space bound. Its last pass is PromotePass on trusted_arm64_arm64_sim_xdp (6,280,600 instructions). The input source is 465f9495fad3d0695068ef58c4e1bc99cd1cd365. phase-measurements.json and the retained aframe176 phase logs record the measurement. This resolves the predecessor's pending promotion result.

Saved candidate e2c57c5b4ab4864a6379cd241f19156081096a35 adds constant-aware decoded-register selection, following design.md's faithful interpreter specialization sentence. Its 204 focused register/SP/invalid-register/tag/width cases match the baseline and the standard-C path, including dynamic operand evaluation counts. A constant-read IR comparison emits 27 instructions for both baseline and candidate. The full post-5VMIVk generation from this candidate ended in the frontend with exit 134 after 72.3 seconds, at 5,338,452 KiB maximum child RSS, under the address-space bound. It used ordinary -g metadata. This run produces no B. The saved candidate is not landed; its worktree was saved and removed at 11:05:30Z, under /workspaces/kprog-raw/worktrees-saved/kprog-aframe179-20261206T110530Z/.

A separate installed-LLVM experiment uses the predecessor's retained sliced.bc. opt-18 '-passes=function(early-cse,simplifycfg)' completed under the bound in 23.53 seconds at 2,054,140 KiB peak RSS. The next pass reports 4,749,996 entry instructions, compared with 6,280,600 before local state simplification. state-instructions.json records the streamed module histogram: 707,588 allocations and 39,590 PHIs. The allocation count is unchanged from the sliced input; the earlier module had 42,144 PHIs. No textual IR is printed or retained as raw evidence.

Promotion/O2 is running on 4,749,996 entry instructions; final peak and exit are pending. This experiment uses installed LLVM and compiler intermediates only; it has no dependency on the removed worktree. state-measurements.json is a dated snapshot; phases.tsv and the completed time logs are authoritative. summarize.py refreshes the snapshot.

requests.tsv retains the named 20 requests: 13 Tracee and seven OTel. The current shared index has zero records for these ids. There are zero new B, comparisons, claims, loads or verdicts in this step. The fixed aframe171 manifest snapshot and its indexed coverage, 260/326, remain unchanged:

| Application | Before accepted/manifest | After accepted/manifest |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Exact next step: Run python3 /workspaces/kprog-raw/aframe179/summarize.py when phases.tsv contains promotion. If promotion finishes within the bound, integrate early-cse/simplifycfg before promotion with the bounded frontend route in a fresh task worktree, retaining BTF function/type metadata. If promotion still exceeds the bound, use state-instructions.json to reduce the 707,588 allocation sites or measure local state simplification before scalar replacement. The saved selector candidate has no measured constant-read IR reduction and is not a demonstrated memory fix. Generate only the named requests without retained acceptance; compare prescribed retained refused B with bsame.py where a prior B exists, claim each changed B, perform its one first 16 GiB guest load, add its verdict, and land only a gain.

Background: ["101976       1 Ss         02:11  3868 bash /workspaces/kprog-raw/aframe179/simplify-state.sh", "102660  101976 S          01:47  1704 /usr/bin/time -v -o /workspaces/kprog-raw/aframe179/promotion.time taskset -c 8-19 /usr/bin/opt-18 -debug-pass-manager -passes=function(mem2reg),default<O2> /var/tmp/kprog-tmp/aframe179/state-simplified.bc -o /var/tmp/kprog-tmp/aframe179/frontend.bc", "102661  102660 R          01:47 1442444 /usr/bin/opt-18 -debug-pass-manager -passes=function(mem2reg),default<O2> /var/tmp/kprog-tmp/aframe179/state-simplified.bc -o /var/tmp/kprog-tmp/aframe179/frontend.bc"]. Expected outputs: /workspaces/kprog-raw/aframe179/promotion.log, promotion.time, phases.tsv and simplify.rc, and successful /var/tmp/kprog-tmp/aframe179/frontend.bc. Completion time is unmeasured; the preceding promotion attempt ended after 2:36.26. Instruction analysis has completed. The generation worker 99061 has completed. The remaining measurement is independent of the removed worktree, so the session ends under the no-wait rule.

Blockers: production generation under 6 GiB remains unresolved for 20 requests. The saved source candidate's frontend also exceeded the address-space bound; a metadata-preserving bounded frontend implementation remains necessary. Local state simplification's following promotion/O2 measurement is pending. No source change is landed.
