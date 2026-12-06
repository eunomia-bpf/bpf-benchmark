Candidate 866b1c92caeb06e0bf45cdebc5b25b946ef282b5 (unlanded): Publish counted-copy register state at native exits.
Collected aframe197-000 once; identity checks passed; indexed refusal under the original aframe197 claim.
Standard checker: B27629; processed 16777217; stack 448 bytes. Prior B at aa16b20cc8 remains refused at B22095.
BTF: generated line 51094 -> P 0x3c60, ldr x8, [x13]; memory-dispatch instruction location, state-growth source still to measure.
Tracee named 0/1 -> 0/1; supplied application Tracee 139/169 at a9396ba5e1; supplied arm64 census 263/349. No application-wide measurement.
No production change landed. aframe197 and empty aframe201 worktrees saved and dropped.
One diagnostic capture submitted to the Spark1 relay: spark-relay/req/aframe201-1.sh. No repeated verdict load or generation.
Pending remote PID: res/aframe201-1.out and /home/yunwei37/kprog-verify/aframe201/worker.pid; log: /home/yunwei37/kprog-verify/aframe201/worker.log.
Transfer server PID 234681, port 20201.
Expected diagnostic archive: /workspaces/kprog-raw/aframe201/aframe201-diagnostic-result.tar.gz, within ~10 min after relay dispatch.
Exact next step: collect once, run /workspaces/kprog-raw/aframe201/analyze.py, map histogram B sites through BTF and native-lines.json; then implement the measured lowering and generate/compare/claim/load this named request once per changed B. Inspect relay/driver logs if capture does not arrive; do not redispatch.
Blocker: diagnostic state evidence pending; no measured lowering change or acceptance yet.

Relay status at handoff: request queued; res/aframe201-1.out and .rc absent, so no remote PID or diagnostic result is available yet. Receipt commit 7961051d00 records the indexed refusal.
