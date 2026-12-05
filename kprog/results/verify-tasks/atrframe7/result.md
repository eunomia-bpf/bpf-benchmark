# Handoff for atrframe8

The named request post-r9Lp3W retains 0 accepted / 1 refused. No new load or claim was started. The predecessor generation completed with a measured 544-byte rounded frame chain. The next candidate is committed as 9900fbe2576df5ede06592a5a6b4a7db019dceb2 in /var/tmp/kprog-worktrees/kprog-atrframe6. Keep wt.sh task name atrframe6 and land or save/drop it before its inherited three-hour TTL. Raw output remains /workspaces/kprog-raw/atrframe7/.

## Running generation

Started 2026-12-05T18:06:48Z; parent PID 68436. Expected completion around 18:17Z is an estimate. One worker uses lab CPUs 8-19; the 6 GiB limit applies only to the generation subshell. Script: generate-stack8.sh. Log: generate-stack8.log. Exit receipt: generate-stack8.rc. Output: gen-stack8/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/{gen.json,artifacts.json,trusted_arm64.bpf.o,trusted_arm64.proof.o}.

Process snapshot at handoff:

```

```

## Exact next step

1. Read generate-stack8.rc and gen.json. Generation errors start at generate-stack8.log. Once complete run python3 /workspaces/kprog-raw/atrframe7/inspect-stack8.py. It computes frames, compares against the most recent retained indexed B in atrframe1 using bsame.py, writes context-stack8.json and stack8-record.json, and performs read-only vindex lookup. It neither claims nor loads.
2. Same executable B keeps its retained verdict with no load. For a different B whose rounded chain fits 512 bytes, honor vindex claim with task atrframe8: exit 0 retains the indexed verdict, exit 1 permits one first load, exit 3 defers, exit 2 needs context correction. Guest loads run outside the generation memory limit.
3. The existing prepare.py, load.py, server.py and collect.py in the raw directory provide the Spark arm64 guest route. Before using prepare.py for this candidate, update its paths from gen to gen-stack8, generation exit receipt to generate-stack8.rc, context to context-stack8.json, claim identity to atrframe8, and retained comparison input to atrframe1. Archive paths and the verify_guest.py generation directory in load.py must both refer to gen-stack8. Use a fresh output phase, archive, guest log and remote job directory; do not reuse atrframe7-000. Use Windows OpenSSH/scp for spark1. Record the first verdict immediately with vindex add, then summarize with vlog.py.
4. If accepted, ensure freeze evidence remains current and run wt.sh land atrframe6. If still at the processing limit, run the arm64 agenerr21 capture once for that newly indexed B and record its measured instruction. If the new frame chain remains over 512, begin with stack8-record.json and helper spill lifetimes in arm64_sim_bpf_probe_load_into; no guest load was authorized for the prior over-limit candidate.

Only generation remains active; the continuation starts when its output exists. No server, Spark worker or guest was started by this continuation.
