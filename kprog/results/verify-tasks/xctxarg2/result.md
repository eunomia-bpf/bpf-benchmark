Completed one optimized-IR diagnosis step for post-9f2nfr. No production change, zero new verifier loads. Before named counts: Cilium 0 accepted/5 refused; OTel 0/1; Tracee 0/14. After not measured.

Cause: the load uses pointer PHIs %9569/%9557/%9546, inttoptr(add(ptrtoint(%353),40)), and correlated context-tag PHIs %352/%353 and %341/%342. context_origin only strips tied identities; the constant-offset matcher does not establish this path-sensitive context origin. The native sign guard is present in the captured frontend.

Next exact step: create a task worktree; inspect kprog/x86/packet_bounds_ir.cpp:1058-1103, this receipt's post-9f2nfr-ssa.txt and /workspaces/kprog-raw/xctxarg2/capture/trusted_x86.bpf.bounds-input.bc. Resolve the proven context path through the correlated pointer/tag PHIs and integer constant-address expression, retain the native guard, and emit the load on original ctx with displacement 40. Generate and load the six modified-context requests once each, then land on gain with no accepted request lost. Other 14 cases remain in kprog/results/verify-tasks/xctxarg/result.md and requests.tsv under its raw directory.

Generation source 5739cefd1a999ac39414e20bda520ae816fba857; verification source last commit c6db3ef927932077af2c9cbe7b9507c483d222f9. Worktree dropped. Blockers: none. The broader 20-request task remains open.
