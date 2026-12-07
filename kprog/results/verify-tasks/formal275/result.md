Formal proof changes committed and pushed:
f5b19327eb8e9ce395c6bf84680e95dec0036736 — Align the shift overflow-flag proof with the current export.
3cb9760c4cb3a3fd7a460ffdf8281032e7981dbe — Preserve the overflow frame theorem incoming hypotheses.
Production source changes: 0. Net formal proof changes: 26 added / 26 removed lines. New B generations / loads: 0 / 0.
Final theorem names and incoming hypotheses match the baseline; signature-comparison.json records all 14 declarations.
The targeted OF build passed for the initial candidate corresponding to f5b19327eb; that candidate also renamed the frame exclusions. The follow-up commit restores those original exclusions as required.
Full make check at 3cb9760c4cb3a3fd7a460ffdf8281032e7981dbe: exit 2; first failure KProgFormal/ClightRefinement/X86ShiftFlagOF.lean:263:66: unsolved goals.
The original body_internal failure at line 76 is resolved. The frame theorem retains exclusions for _t'212 through _t'216, while afterTemps now performs the actual exported writes to _t'204 through _t'208. For id = _t'204 the original exclusions do not establish preservation of the incoming value.
The same full check also reports X86LogicFlagClassify.lean:40:43 and :58:51: unsolved goals; that module was unchanged.
Full check finished 2026-12-07T16:34:09.615844+00:00. No background jobs remain from this task.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1. Retained OTel 1/1 and Tracee 4/4 stay recorded.
Evidence: kprog/results/verify-tasks/formal275/; raw logs and statuses: /workspaces/kprog-raw/formal275/.
Blocker: the original frame exclusions describe the preceding export; they do not imply the preservation equality for the current exported writes.
Exact next step: resolve the frame contract at X86ShiftFlagOF.lean:259-264 against the actual _t'204.._t'208 writes under the requirement to preserve incoming hypotheses. The case id = _t'204 with an arbitrary incoming value shows why identifier alignment alone cannot close the original equality. After resolving that contract, build X86ShiftFlagOF, commit the proof-only group, and continue make check with X86LogicFlagClassify as the next reported module.
