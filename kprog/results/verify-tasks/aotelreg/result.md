Step complete: recorded the source-provenance diagnosis; implementation remains open.
No production change, B generation, or stock-verifier load in this step.
OTel historical records: ascalar 5/6, aotelidx 5/6, with different membership.
post-4PVpCs: accepted in ascalar candidate4, refused B3571 / 2671 processed in aotelidx.
post-BxGDlf: refused in ascalar, accepted in aotelidx.
Blocker to requested bisect: no generator changes in e1bc8f9c2d..069092a5cd.
Exact next step: isolate the interaction of c14f4a5747's BPF stack-address addition and the ascalar local scalar cache on current master; generate one new post-4PVpCs B and load it once, then check all six OTel requests if it gains.
Start files: kprog/arm64/arm64_sim_local_bpf.h (ARM64_SIM_L_STACK_PTR_INTO), /workspaces/kprog-raw/ascalar/candidate4/applied.patch, /workspaces/kprog-raw/aotelreg/source-diagnosis.json, /workspaces/kprog-raw/aotelidx/application.tsv.
Receipt: kprog/results/verify-tasks/aotelreg/README.md and source-diagnosis.json.
