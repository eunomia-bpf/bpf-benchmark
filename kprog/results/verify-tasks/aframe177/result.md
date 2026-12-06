Request post-m1Ugyx: B generated at `107179b30b164d4fd8918ab6ae3d48ff3ba1cc3c` is accepted. Its first actual checker load processed 324,767 instructions with a 256-byte stack. The computed map-address and linear packet-end translation changes are landed at `9ed508b6ac537f4bb797e61b994d4ead2ca183eb` through wt.sh; the task worktree was removed.

Production commit `9ed508b6ac` changes 26 lines added and 2 removed across the arm64 header, provenance translation and dated freeze-open evidence. It restores candidate 107179b30b's production patch unchanged on current master. The design sentence is `忠实解释器 I (不插任何检查的纯翻译器)`: the translation retains the computed pointer at the existing null observation and the native linear packet-end ABI identity, with native recovery and atomic effects preserved. The candidate's seven linear-end checks and six modular-address observations pass. Generation took 93.318 seconds, peak child RSS 2,544,072 KiB under the 6 GiB process bound. bsame.py reports different from aframe172; the retained comparison and focused evidence are included.

The predecessor's Spark result was load-error, rc 1: artifacts.json named gen2 object paths while its archive stored them under gen. The simulator object could not be opened (ENOENT), before checker processing. `prior-load-error.log.gz` preserves that output; vlog.py gives B-, processed=-, stack=-. The original aframe174 reservation remained held, with no checker verdict. This task repaired the archive's member paths and generation-directory argument; the transfer check confirmed both metadata object paths exist and the B bytes equal the retained candidate. No regeneration or new claim was performed.

Relay aframe177-001 ran on spark1 (spark-9773), worker PID 1919271. Its detached 16 GiB guest used the original verify_guest.py and verify-b, outside generation memory limits. The collector verified the archive, image, binary and result-file identities, summarized the output with vlog.py, then added accepted under the existing aframe174 reservation key `9b8822fb1fe1d45e7e2616d14bcdac5c776b4c8a1a9b87aa4979200631a3b204`. The reservation was released by the durable add. Both generation source and verification-tool identities are 107179b30b. This task has one actual checker load and zero repeated checker loads.

Accepted / manifest totals, carrying aframe174's baseline and this landed request's delta:

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 261/349 |

The compiler candidate's load log, indexed verdict, Spark identity, focused checks, generation resources, transfer scripts and landing log are retained here. Full raw output remains under `/workspaces/kprog-raw/aframe174/` and `/workspaces/kprog-raw/aframe177/`. Workspace collector PID 86530 completed; transfer-server PID 86529 was stopped after collection. The Spark worker completed its archive upload; its relay timeout caps its lifetime. No task worktree or background work remains for this problem. No timing or paper work ran.

Next step: carry post-m1Ugyx's retained acceptance into the coordinator census at landed source 9ed508b6ac, with no regeneration or reload. The named problem is complete. Blockers: none.

Earlier receipt `94d059f612` records the transfer path correction before the result was collected.
