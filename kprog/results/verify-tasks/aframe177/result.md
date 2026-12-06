Candidate `107179b30b164d4fd8918ab6ae3d48ff3ba1cc3c` for request post-m1Ugyx has no collected checker verdict. The aframe174 driver exited at its verdict assertion after the guest returned `load-error`, rc 1. The retained log reports ENOENT opening the simulator object; it has no checker instruction, processed count or frame report. `vlog.py` classifies it as load-error, B-, processed=-, stack=-.

The retained artifacts.json names `/workspaces/kprog-raw/aframe174/gen2/<request>/trusted_arm64.bpf.o` and its proof object. The transfer archive placed these files under `aframe174/gen/<request>`. verify_guest.py opens the metadata's absolute object paths, so the checker was never reached. All prior output remains under `/workspaces/kprog-raw/aframe174/` and the prior load-error is copied here.

The repaired archive preserves the original gen2 object paths, with the guest generation argument selecting that directory. Its static transfer check covers both object paths and confirms B bytes equal the retained candidate. The archive has 11 members. The generated B, P, compiler sources, checker, kernel, and verify_guest.py have zero changes in this task; no regeneration or new claim was performed. aframe174's bsame comparison with aframe172 remains different. Both the source and verification-tool identities remain `107179b30b164d4fd8918ab6ae3d48ff3ba1cc3c`.

The existing reservation key `9b8822fb1fe1d45e7e2616d14bcdac5c776b4c8a1a9b87aa4979200631a3b204`, owned by aframe174, covers the first actual load. Read-only index lookup returned no retained verdict. The aframe177 collector adds an actual accepted/refused verdict under that existing owner, after checking archive, image, binary and returned file identities. A further pre-verdict load error is recorded without adding a verdict or releasing the claim.

Accepted / manifest totals carried from aframe174:

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Relay request `/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe177-001.sh` targets spark1. It starts a detached 16 GiB guest load outside any generation address-space bound. Workspace transfer-server PID 86529, collector PID 86530. Spark worker PID will be in `spark-relay/res/aframe177-001.out`; Spark files live under `/home/yunwei37/kprog-verify/aframe177-load2/`. Expected archive: `/workspaces/kprog-raw/aframe177/aframe177-000-result.tar.gz`; expected verdict and summary: `results/aframe177-000/arm64_qemu_corpus_19700101_000003_297251-post-m1Ugyx.json` and `.vlog.txt`; index result: `index-add.log`; completion: `driver.done`. Relay dispatch is expected at its next poll (about 30 seconds), then the guest normally finishes within a few minutes; the Spark worker has an 1800-second timeout. No production worktree was created.

Next step: when driver.done exists, collect records.json and the single indexed verdict; do not claim or load this B again. On acceptance, restore saved candidate 107179b30b in a fresh wt.sh task worktree on current master, add current freeze-open evidence, and land through wt.sh. On refusal, summarize only the verdict, processed count and first instruction with vlog.py, map that instruction to P, and implement the measured semantics-preserving correction in a fresh task worktree. Generate under 6 GiB; compare the new B with bsame.py before any load; each different B receives its own first-load claim. If the relay request remains pending, the external dependency is relay dispatch; the current session ends with the existing reservation preserved.
