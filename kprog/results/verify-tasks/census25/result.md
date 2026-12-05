Completed the two-architecture retained-verdict ownership census.

Snapshot 2026-12-05T10:17:01.385500+00:00, master 6046618c1362ac705a580f57885e0d37603960c6. No generation, loads, claims, production edits or background jobs. Retained acceptance totals at entry and exit: x86 298/385; arm64 243/325.

Application accepted/total before -> after:
- x86 bcc: 25/25 -> 25/25 (prior census 25/25).
- x86 cilium: 59/64 -> 59/64 (prior census 59/64).
- x86 katran: 1/1 -> 1/1 (prior census 1/1).
- x86 otel: 13/14 -> 13/14 (prior census 12/14).
- x86 tetragon: 68/116 -> 68/116 (prior census 68/116).
- x86 tracee: 132/165 -> 132/165 (prior census 131/165).
- arm64 bcc: 23/23 -> 23/23 (prior census 23/23).
- arm64 cilium: 27/27 -> 27/27 (prior census 27/27).
- arm64 katran: 1/1 -> 1/1 (prior census 1/1).
- arm64 otel: 6/6 -> 6/6 (prior census 6/6).
- arm64 tetragon: 66/114 -> 66/114 (prior census 66/114).
- arm64 tracee: 120/154 -> 120/154 (prior census 98/154).

The prior published census tables contain x86 296 and arm64 221 acceptances. Existing task observations add two and twenty-two retained acceptances respectively. post-zL9Ezm reuses the copyhelper43 B/context identity of post-3almT5; alias-lookups.json.gz preserves the object/context lookup. These are reconciled earlier results, with zero new measurements. landed-associations.json binds all 24 imported accepted sources to ancestors of the pinned master, using direct ancestry or identical production patch identity across rebasing.

Refusal ownership: x86 87 = 53 running + 34 closing inquiries + 0 uncovered. arm64 82 = 46 running + 22 closing inquiries + 14 uncovered. refusal-groups.tsv contains every class and request. xrange14, xdivscalar2, xunbound and xscalarmem16 provide additional closing source-contract receipts. The four pside36 requests retain their earlier acceptances alongside the later B refusals and unresolved proof obligations.

Exact next step: assign one compiler task to each uncovered request in uncovered.tsv. The thirteen processed-instruction-limit requests are post-B0KoCB, post-BaOvv0, post-HjFXMH, post-LZV15h, post-TnsNgx, post-X3m69G, post-dO0ERA, post-djjiwy, post-jJaGUV, post-pG39bL, post-pweIsT, post-r9Lp3W and post-zxoS6w. Start with representative post-B0KoCB at B57660, its B_object and verifier_log in uncovered.tsv, and kprog/verifier_shaping.py plus kprog/arm64/micro-prog/generate_micro_sim_proofs.py. The frame request is post-bdmdyi at B20925, stack write offset -536; start with its retained B/log in uncovered.tsv and the same generator. Read the current source and existing task ownership before implementation.

Table scope: status selects a retained acceptance when one exists; otherwise it selects the most recent indexed refusal. Each refusal class and B index comes from vlog.py on that indexed log. Indexed candidates keep their own B/source identity; the tables do not assert that a refusing candidate was landed. Accepted census observations without a matched accepted index row remain accepted and explicitly carry an unavailable-association label (70 requests). Their baseline receipt is the evidence, and the index contains other versions of those requests. No new B is produced to fill that metadata gap.

index-snapshot.tsv.gz pins the index; lookups.json.gz, alias-lookups.json.gz, prompts.json.gz and vlog-summary.tsv.gz retain the lookup and ownership inputs. build.py and finalize.py describe the collection and reconciliation. Snapshot receipt files record the source paths; no running workflow was paused. Blockers to this named step: none. No PIDs or finish estimate apply.
