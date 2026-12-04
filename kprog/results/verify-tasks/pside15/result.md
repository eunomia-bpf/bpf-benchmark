# Step result and next dependency

Result: recorded the cause with four exact P entry instruction sequences,
four B refusal excerpts, checker states, retained object/context hashes and
four matching read-only verdict-index lookups. All four retain refusal.
Production commits: none. New generation and loads: zero.

Named scope counts: Tracee x86 0/2 -> 0/2; Tracee arm64 0/2 -> 0/2.
Other applications received no work or census. The prior physical-entry
inventory remains 3/62 as recorded in `../pside/result.md`.

Blocker: the physical-entry input contract supplies no established relation
between the word at168 and an admitted socket pointer when the word at88 is
2 or10. The native instructions themselves establish only the scalar guard
and nonzero argument. The stock helper contract requires socket provenance.
The known public-context conversion reads physical24, which changes the
address relative to the frozen native P read. An instruction-local typing
patch therefore has no established soundness basis.

Exact next step: resolve the admitted physical-entry input contract before
another candidate for these four requests. Prove either that every admitted
entry satisfying the guard gives bytes168..175 socket provenance, or that
the helper path is unreachable over that complete domain. A proof must cover
actual cgroup producers, prior attached programs and reinjection paths; the
retained test-run observation establishes only its narrower path. If neither
fact holds, record the source ABI obligation and leave these B refused.

Start from `evidence.json` in this directory (P and B excerpts, layouts and
kernel cgroup entry), `../pside/pside11-analysis.md`,
`../pside/pside11-entry-source-evidence.txt`,
`../pside/pside8-layouts.json`, and
`/workspaces/kprog-raw/pside12/source-model.json` (guard algebra only;
its indexed-map discussion is a separate problem).
Relevant current source: `kprog/x86/README.md:81`,
`vendor/linux-framework/kernel/bpf/cgroup.c:1561`,
`vendor/linux-framework/net/core/filter.c:1889` and `:10098`,
`vendor/linux-framework/net/bpf/test_run.c:985`,
`vendor/linux-framework/include/linux/skbuff.h:1057`.

No background jobs were started. Pending PIDs and expected finish times: none.
The pside15 worktree was dropped; all evidence remains on the PVC.
