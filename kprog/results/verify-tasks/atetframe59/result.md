Production candidate: 1b5f52a4ea7d8dec0cc84cf7cd6b1133d39abd96 (eight commits preserved, unlanded).
Both new B objects have indexed refusals from atetframe58; this task added zero loads.
post-JJoagQ: frame 560 B; B224287 writes 8 B at R10 -520; processed 254294; generated C14398, ARM64_SIM_BPF_CALL_bpf_map_lookup_elem().
post-BZEDvA: frame 568 B; B228314 writes 8 B at R10 -536; processed 82515; generated C14663, same call statement.
Tetragon representatives 0/2 -> 0/2; frame group 0/16 -> 0/16. Other applications unchanged by this task.
No production landing. Saved all eight commits and dropped atetframe58; transfer server PID 103696 stopped after command-line check.
Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe58-20261205T235617Z.
Exact next step: restore the eight saved commits in a fresh task worktree, trace B224287's retained physical spill to its reaching-definition component at C14398, reduce physical frame storage by at least 48 B with type/interval/tag dependencies preserved, then generate the still-refused representative, compare to retained B, claim and load a changed B once. Corresponding post-BZEDvA site: B228314/C14663; excess 56 B. Proceed to the other fourteen only after a representative gain.
Blocker to landing: both representatives remain refused for physical stack-frame stores beyond 512 B. Exact component ownership needs mapping in the next implementation task.
Background jobs: none.
Receipt: kprog/results/verify-tasks/atetframe59/README.md.
