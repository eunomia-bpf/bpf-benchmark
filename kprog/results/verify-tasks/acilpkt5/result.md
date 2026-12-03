# acilpkt5 handoff

Production 10daa4c1bf fixes headlen/data provenance over the checksum branch continuation, including P 0x278/0x280 and later branches. Both newly generated B programs are accepted by the stock verifier: post-JtM20y processed 6740, stack 248; post-p6yvsV processed 5135, stack 96. Targeted Cilium counts are 1/2 retained predecessor -> 2/2 final. The retained full-application census is 25/27; this task ran only the named requests. Verification-tool revision: 7af777daa2130dff6b77289e410a0e3e1cdbb473.

Exact next step: run the coordinator per-program census against the landed master, starting from kprog/results/verify-tasks/acilpkt5/README.md and /workspaces/kprog-raw/acilpkt5/{requests.tsv,final-verifier-summary.tsv,verification-tool.txt}. The same task does not reload retained B. Production delta +87/-1; result evidence and all candidate verdicts are preserved in evidence.tar.gz. No remaining named-program refusal, performance run or infrastructure blocker.
