# atrlimit21 result

Production commits: none. Tracee target pair 0/2 -> 0/2; accepted control
post-1Pr8DN retains 1/1; five-request group retains 1/5. Other apps untested.
Two new B generated, compared against atrlimit14 with bsame.py (both differ),
and loaded once each on spark-9773. post-BYpc61 and post-JKA8lH both refused
at B121876 after 16777217 processed instructions, stack 448. Full logs and
short register/branch excerpts remain in /workspaces/kprog-raw/atrlimit21/.
Generation base 30640b4b47e7cc82609c06b7229a43f1b116558f; verify driver c6db3ef927932077af2c9cbe7b9507c483d222f9.

Compilation completed serially in 485.7 and 493.3 seconds with no address-space
limit. Peak aggregate RSS 6343292 KiB; minimum available memory 97767024 KiB.
The wrapper's final status assignment broke after an in-place launcher edit;
its log/status are preserved, and both per-program records report generated.
The unlanded candidate is saved by wt.sh drop. No task compiler or guest remains.

Exact next step: diagnose remaining private-tag state joins at B122382..122413
-> B71089 against the native path update. Start from candidate.patch,
post-BYpc61-refusal.txt, post-JKA8lH-refusal.txt,
post-BYpc61-source-lines.tsv and post-BYpc61-proof-instructions.txt.
Proof P0x4cd0..0x4cec corresponds to subtraction/mask/two stores/branch;
use gen/*/trusted_arm64.proof.o for those offsets, not request.native.o.
Retain the new B verdicts; a later candidate loads only changed B and checks
post-1Pr8DN before landing. Remaining blocker: both exploration-limit refusals;
P-side versus translation-state cause remains open.
