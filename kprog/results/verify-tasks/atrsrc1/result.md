# atrsrc1 continuation

Source candidate: dfd0421532 (worktree /var/tmp/kprog-worktrees/kprog-atrsrc1; base 9b230e0e9f). Candidate ancestors: b99e77b236, 1c17c2e4ca. No landing yet.

Named requests: post-5BycZy, post-7Qnv2s, post-Fa3tiZ, post-NgKbN3, post-XNsb6b, post-hy9rXv. Tracee named counts: 0 accepted / 6 refused before and retained after. New B verdicts: none.

Generation PID 120854, running, launched on CPUs 8-19 with three workers and a 6 GiB generation-process limit. Expected finish around 2026-12-05T19:25Z (estimate). Expected outputs: /workspaces/kprog-raw/atrsrc1/gen2/*/trusted_arm64.bpf.o, generate2.rc, generate2.log. Scratch: /var/tmp/kprog-tmp/atrsrc1/build2. No guest, load, index claim, or HTTP server was started.

Exact next step:
1. Read generate2.rc and per-request gen.json. Fix any compilation/generation error in this worktree and commit before generating the changed requests in a fresh output directory. Preserve the source identity of existing outputs. Check B-only generated declarations against any required native/proof preprocessing path before landing.
2. When generation succeeds, run python3 /workspaces/kprog-raw/atrsrc1/prepare.py with stdin /dev/null. It pins dfd0421532, compares each new B against atrframe2 using bsame.py, reuses same/retained results, checks frames, and claims only changed B. Read arm-records.json and jobs.json before loading. Review the driver against the latest retained index/receipt if another task recorded these requests.
3. Package/load each reserved B once on the arm64 Spark guest path, outside the generation memory limit. Reuse atrframe2's load/server/collect workflow with the atrsrc1 paths and a free port. Use Windows OpenSSH/scp for spark1/spark2; no Workspace host aliases. vindex claim exit 0 stops with retained verdict; exit 3 defers. Add every actual load result to the shared index.
4. Map each new first refusal. If it reaches P 0x1f80, retain the selector-14/size-88 producer evidence in instruction-evidence.json. If B9540's equivalent tail-byte site remains first, inspect the candidate table dispatch and first loss of the finite producer relation.
5. Land with wt.sh land atrsrc1 only on named-request gains; otherwise retain each candidate verdict and drop/save the worktree after completing the step. Commit the final receipt with coordinator/csub/commit.sh.

Measured cause and evidence: /workspaces/kprog-raw/atrsrc1/instruction-evidence.json, trace.py, trace.json, mapping.json; retained native proof/context paths are in the evidence. Unit results: readonly-test.txt (288 cases). Failed generation logs remain under gen/ and generate.log. Current generation is gen2/ and generate2.log. Full production diff size is candidate-numstat.txt. No background job should be interrupted to change task ownership.
