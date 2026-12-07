Formal-only change committed and pushed: 5a7f064d1360a3fc53f920dbfb70527a115d39e4 — Normalize saved-stack POP statements for Clight export.
Production source changes: 0. Formal changes: 48 added / 2 removed lines. New B generations / loads: 0 / 0.
Historical export commands: a1fdcf36bf^, a1fdcf36bf, bc3d9fe864 and 7f0523802e^ exit 0; 7f0523802e and af9bd3a875 exit 2 with an inactive POP-read macro/struct assignment error; a2f0a86338 and 6f5979a76e exit 2 with the reported parser error.
First export regression: 7f0523802e02c62b6c693a72ba369da2e9a4875b.
Reported parser error introduced by a2f0a8633888fb209eec8632a8db089373d2118f: kprog/x86/x86_sim_inline.h:512:5488; macro definition kprog/verifier_range_shaping.h:186.
Construct: X86_SIM_L_STACK_VALUES_POP_READ expands to a GNU statement expression with local labels.
Change: preprocess packaged Clight exports, translate the POP assignment into its identical statement body plus destination assignment, and give each expansion unique ordinary labels. The raw fallback read stays inside its original branch. Production files are untouched.
X86ContextSkb export now exits 0 and packages 30 parts with byte-exact reconstruction; export PID 1555894 completed at 12:55:26Z.
Native GNU and strict standard-C fixtures both compile and print 37 4 0 (saved path) and 1 0 1 (raw path); this checks lazy reads and two local-label expansions in one function.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and six scoped witness hashes: zero changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 remain recorded.
Full make check: started 2026-12-07T12:56:19Z at 5a7f064d1360a3fc53f920dbfb70527a115d39e4, taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Running stage PID: 1556631. Estimated completion: 13:10–13:20Z, dependent on the Lean rebuild. No check result is recorded yet.
Expected outputs: /workspaces/kprog-raw/formal269/check-status.json and /workspaces/kprog-raw/formal269/check-build.log.
Blockers: none to the parser fix; full check completion remains outstanding.
Exact next step: Read /workspaces/kprog-raw/formal269/check-status.json and summarize check-build.log with coordinator/tools/vlog.py. Commit the completed status and compressed log, refresh the inventory, and record either make check success or its first failing file/line and the commit introducing that failure. Continue from that first failure; keep the formal preprocessing adapter and every retained verdict.
