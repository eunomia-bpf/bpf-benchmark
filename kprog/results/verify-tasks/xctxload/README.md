# Indexed context load

Production commit: 3c28c162e45e88075165c8e21a5d2c775e0b4589. The production diff adds four lines and replaces
two lines in `kprog/x86/x86_sim_local_bpf.h`.

Indexed ABI-slot reads now use the original context base, the complete native
displacement and the native access width, as fixed-offset context reads already
do. This preserves the stock checker's context-slot pointer type through B.
The prior indexed path used probe-read and returned scalar bytes.

Design: `kprog/docs/design.md`, core idea: the faithful ISA interpreter is a pure
translator that inserts no checks; the stock verifier applies its ordinary
safety analysis. The generated P proof object is byte-identical to the retained
P, SHA-256 `76da60462f2c1037f00cce8d260fe57bf450bdc975260e8bdd9f7bf43bdb5665`.
The stock checker and native P are unchanged.

| Application | Request | Before | After | Before processed | After processed |
|---|---|---|---|---:|---:|
| BCC | post-pE4Jx8 | refused | accepted | 572 | 783 |

The retained refusal was `R4 invalid mem access 'scalar'` at B instruction 185,
corresponding to the native dereference at P offset 0xe8. The newly generated B
is accepted, with stack depth 40. Within this named one-program set BCC moves
from 0/1 accepted to 1/1 accepted, with zero accepted programs lost.
Application-wide and all-program counts come from the coordinator census.

Generation base: 7781c68d5869b526b48467520eb0ab2d18a4bc53, with the exact candidate patch in the
verification archive. Generation start/end source identities agree. The load
used `kprog/verify` commit 7af777daa2130dff6b77289e410a0e3e1cdbb473; guest script and loader hashes
agree before and after. One newly generated candidate was loaded once, using
one 3-GiB guest, two vCPUs and one load worker on host CPUs 18-19.

`verification-records.tar.gz` contains the baseline and candidate verifier logs,
load receipts, generation identity, candidate patch, request row, and tool
identities. `artifact-identities.tsv` records P/B hashes. Raw generation attempts
and their errors remain under `/workspaces/kprog-raw/xctxload/`; initial failures
were missing sparse dependencies and a corrected macro line continuation.

Landing completed through `wt.sh land xctxload`; the task worktree was removed.
The next step is the coordinator's census at master to obtain the wider counts.
