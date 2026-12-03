# abblabels result

Landed `ff1964cf87e6f4bd19150da36974a289477e66e2`: preserve llc basic-block labels for ordered arm64 MIR.
post-1Pr8DN accepted (4,892,966 processed; stack 424).
post-5sOQk2 refused at B6534 (7,059 processed; stack 360), map_value pointer plus 4294967168.
Named acceptance counts: tracee 1 -> 1, tetragon 0 -> 0.
Verification tool: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Production: 2 added lines, 1 removed line; one new llc option. No tests added.

Next: coordinator census at master; inspect post-NseALb and post-RWetOk generation records in /workspaces/kprog-raw/amircrash/gen-candidate4/ and requests4.tsv. Keep the two completed verdicts in /workspaces/kprog-raw/abblabels/verdicts/.
For the remaining post-5sOQk2 refusal, start a separate task comparing P's native arithmetic with B6518/B6534 using requests.tsv, post-5sOQk2-refusal.txt, and kprog/arm64/trusted_specializer.py.
No blocker remains for the requested label-option change.
