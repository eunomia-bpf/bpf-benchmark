# arm64 stack-arena address provenance

The candidate emits the arena pointer addition as an ordinary BPF register addition in a volatile statement inside the existing stack-provenance branch. The stack index calculation is retained. The production diff adds 11 lines to `kprog/arm64/arm64_sim_local_bpf.h`.

Design: `kprog/docs/design.md`, verification step 2: the service specializes the faithful interpreter to P, compiles the resulting C into straight-line eBPF, and submits it to the stock verifier.

Run: `/workspaces/kprog-raw/aaddress/gen3`. Source: `e9d0bfd40b5b840144b41f04541f06d8fba139a6` plus `candidate.patch`. The verification script is from that same commit; its blob, content hash, and the retained loader binary hash are in `verify-tool.txt`. `kernel.txt` records the kernel image and target BTF hashes. The Spark KVM guest used that kernel image and reported `7.0.0-rc2+`.

The retained `verify-arm64-20261202/verdicts-head` baseline has Cilium 10/27 and OTel 4/6 accepted. This candidate has Cilium 11/27 and OTel 5/6 accepted. Cilium `tail_handle_ipv4` (`post-5OzNAT`) and OTel `perf_unwind_stop` (`post-4PVpCs`) changed from refused to accepted. There were zero losses and zero missing verdicts among these 33 requests.

Each request used newly generated B and received one stock-verifier load. The affected phase loaded the two named programs; the application-rest phase loaded the remaining 31 programs in one guest with two workers. `counts.tsv`, `programs.tsv`, `check.json`, and `receipts.tar.gz` retain the counts, per-program statuses, B hashes, generation identities, verifier logs, and guest logs. `baseline-evidence.txt` retains the original refusal instructions.

Production delivery is pending. The required `/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh` changes directory to `/workspaces/repository`, updates `refs/heads/master`, and resolves its hook as `.git/hooks/pre-commit`. These operations do not implement the current detached-task-worktree commit contract. The candidate passed the existing pre-commit hook using a private index in the task worktree. The production patch is retained at `/workspaces/kprog-raw/aaddress/candidate.patch` for the worktree commit entry to be repaired and the change to be landed. The coordinator's master census follows production landing.

The task worktree and its libbpf dependency worktree were removed on 2026-12-03 after the raw patch and receipts were saved.
