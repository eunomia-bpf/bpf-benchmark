Proof-only migration: retained scalar continuation correction and checked further source migrations.
36190545db3b4bb606425fb579eb54fd8b1b989e Align caller entry scalar continuation with current export
86401c19c36c5c552d4a5e5f0659903222081f34 Align helper setup with the current caller continuation
0c5582f40bcab862553f23032531a96ba7f185bd Derive signed comparison execution through exported opcode selectors
73574966422e57d486d70b50307396a7a7d483cf Propagate the exported continuation through helper entry proofs
e2b5ece9271ac6c211aee082b5dfb6976ebd0059 Align the fixed header continuation with the current caller export
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses: 4/1/1.
Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused builds: scalar continuation 0 (retained formal146); helper147=0; cmp147b=0; cmpexit147=0; movhelper147=0; helperentry147=0; continuations147=1.
First restarted closure exit 1: Arm64ProgramEntryCmpGt.lean:53:103 and Arm64CiliumCallerHelperSetup.lean:150:19; corrected in the commits above.
Ordered confirmation: closure147d=None; full147d=None; check147d=None.
PID 35579; running; stage continuations147b; expected finish estimate 2026-12-05T22:53:32.931181+00:00.
Pending proof paths: 7; exact paths and hashes are in pending-proofs.json.
Next observed obligation: none reported yet.
Next step: Read continuations147b.rc and continuations147b.log. The running finish147.sh commits the seven remaining caller continuation proofs only after exit 0, then runs closure147d, full147d, check147d. Read the active stage log and exit file under /workspaces/kprog-raw/formal146/. Ordered confirmation runs closure147d, full147d, check147d. On a failure, fix the first reported proof obligation, run its focused module build, commit it, and continue confirmation. Once all three pass, derive LR and word/tag execution from the actual generated inline LINK caller, source environment and allocation, keeping the addressing array and borrowed pointer table as distinct heaps.
Receipt: kprog/formal/results/m5-m6-formal147-20261205.
