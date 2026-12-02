# Relative stack offsets and queued-trial repair

The queued map-result sign trial remains PID 141397. Its raw job log is `/workspaces/kprog-raw/verify-fix-scalar11-20261202/job.log`. It has not entered its generator window and has no new verdict. The active exclusive writer is vfsmall8, PID 137964, in corpus generation. `queue-state.txt` records the observation time, process states and completed generation records.

The queued script had an unterminated Python string in its application-verdict check. The edit script also emitted a literal newline inside a C++ string. Both are repaired. The PUSH candidate now converts its captured native RSP bits to a relative offset before forming a private-arena pointer, retaining the predecrement RSP value. These changes affect trial scripts; production generator files have not been changed by this task.

`offset-edit.py` prepares the next sleep-helper trial. A STACK-tagged register and saved stack cell retain their relative stack offset; pointer consumers materialize the arena address, while numeric consumers add the native entry stack base. The trial also applies the previously characterized immediate-width stack facts. Design: the faithful interpreter is specialized to P to produce B for the stock verifier.

`offset-trial.sh` is running as PID 163507. It waits for PID 141397 to end, records its outcome, then obtains its own exclusive window. It generates and loads the affected sleep-helper request with kprog/verify and restores its generator hunks before releasing the lock. Raw output is `/workspaces/kprog-raw/verify-fix-scalar12-20261202/`. The next step after that verdict is to inspect the first remaining refusal; an accepted candidate still needs its application's and full-corpus checks before a production commit.

## Retained acceptance counts

These are the preceding committed receipt's counts. The after column has no new measurement.

| Application | Before accepted / requests | After |
|---|---:|---|
| OTel | 6 / 14 | pending |
| Tracee | 17 / 167 | pending |
| Tetragon | 17 / 117 | pending |
| BCC | 20 / 25 | pending |
| Cilium | 33 / 64 | pending |
| Katran | 0 / 1 | pending |
| Total | 93 / 388 | pending |

## Checks

The two shell scripts pass bash syntax checks; their embedded Python blocks and the three edit scripts parse successfully. The narrow-cell patches pass their dry-run application checks against the current header and analysis file. `script-checks.txt` retains the syntax results. The stock-verifier result remains pending the preceding writer window.
