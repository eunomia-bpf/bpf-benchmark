aframe288 implemented the helper prototype and closed caller-read forwarding repairs; fresh generation is running. No production landing and no new checker verdict.

New candidate commits:
- d201db374a Record helper prototype and scalar forwarding repair evidence (six current freeze-open rows).
- 8ae374d033 Preserve outlined helper types and forward closed caller capture reads (61 added/16 removed production lines, focused test scripts).
- 38f8b23635 Read fixture BTF records without importing a command-line comparison driver (test repair).
The 27 predecessor candidates were restored onto current master; all 30 candidate commits are named in candidate-commits.txt. Candidate tip: 38f8b236353a925dd9a0f823be41e299a3bb913b. Worktree: /var/tmp/kprog-worktrees/kprog-aframe288, created around 06:12Z; keep its detached HEAD unchanged during generation, then land on a named-request gain or save/drop after recording the outcome, before 09:00Z.

Measured cause and change: fresh final capture caller read %41270 = load ptr, ptr %41268, align 1 made the former caller-closure check decline scalar forwarding. The repair forwards caller reads only from unique, type-matching stores dominating each read, after establishing that the helper only reads the record. Outlined debug prototypes now describe the actual return and parameter types. No source-program memory effects or runtime predicates are added.

Checks completed: nine eligibility cases; four executable comparisons over 65,536 inputs each at O0/O2; pointer and scalar helper debug/BTF prototype tests; LLVM module verification. Applying the repair to the retained freshly generated IR produces helper signature (ptr, i64, ptr, i64), debug type list {void, ptr, u64, ptr, u64}, greedy frames 472/16 B and rounded chain 512 B. These are compiler diagnostics, not a new guest verdict. Fresh generation must establish its own BTF and frame measurements.

Counts before -> after, carried forward without census: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1. B at 29c9868d7e retains its indexed pre-checker BTF load-error; B from aframe246 retains its recorded refusal.

Running job: PID 1240447, /workspaces/kprog-raw/aframe288/generate.sh, started 2026-12-07T06:26:16Z. Expected completion around 06:46Z based on the preceding 1,150.9-second generation, plus frame measurement. Generation is limited to 6 GiB and CPUs 8-19. Outputs: generated/<request>/gen.json, trusted_arm64.bpf.o and proof; generation.rc, new-frames.log, new-live.log, pipeline.done; captured final IR /var/tmp/kprog-tmp/aframe288/generated-final.bc. Log: /workspaces/kprog-raw/aframe288/generation.log. No server or Spark job has been started and no new claim has been made.

Exact next step:
1. Read generation.rc and pipeline.done. Summarize gen.json and new-frames.log. Keep the worktree HEAD unchanged until gen.json records the same clean source identity at start/end.
2. Run bash /workspaces/kprog-raw/aframe288/prepare-load.sh < /dev/null once. package.py first checks every BTF FUNC prototype and a four-scalar helper, requires rounded chain <=512 B, compares with the most recent retained aframe286 object using bsame.py, and claims only a different B. Claim 0 retained and 3 busy stop before loading; 1 reserves this first load; 2 needs correction. No second claim grants a load.
3. On reservation only, preparation starts an HTTP server on port 19688 and submits relay aframe288-001 to Spark1. Relay load driver uses a 16-GiB guest outside the generation limit. Current Workspace address is 10.42.1.20; refresh hostname -I and load.py/relay-load.sh if the pod restarts. Files return as aframe288-000-result.tar.gz. If no relay result arrives, inspect the one submitted request rather than submitting another load.
4. Once the archive exists, run python3 /workspaces/kprog-raw/aframe288/collect.py < /dev/null; it records the observation with vindex add and summarizes with vlog.py. Preserve load-error observations too. On named-request gain, bash coordinator/wt.sh land aframe288; otherwise record measured cause, save/drop the worktree, commit the final receipt with csub/commit.sh, and stop the transfer server PID recorded in server.pid.

Blocker to completion: fresh generation is active; its comparison, indexed first load and landing are outstanding. No further independent compiler work is needed before those outputs exist.
