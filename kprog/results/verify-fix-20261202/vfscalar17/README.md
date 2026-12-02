# Native context ancestry and refusal inventory

programs.tsv lists 45 Tetragon requests: 14 generic_kprobe_process_event,
14 generic_kprobe_actions, 14 generic_kprobe_filter_arg and three
generic_retkprobe_filter_arg. Each row records its P object hash and the
retained verdict from vfsmall13/programs.tsv. counts.tsv retains that
388-program census; this inventory performs no new verifier load.

native-context.tsv traces the entry context in P for generic_kprobe_actions.
The entry saves RDI in RBX and passes it to do_action, which saves it in R13,
stores it at RSP+0x68, reloads it and passes it to bpf_get_stackid at P 0x389d.
The P object SHA-256 is
e0a31a30dfc9949ea729222ee34267ba1b98a74ad7c79fab3a01379040768d0d.
The retained vfscalar11 B load instead reads raw private-arena bytes at
B20042, reloads a scalar at B20097 and is refused at B20101 with
R1 type=scalar expected=ctx. The matching log is
/workspaces/kprog-raw/verify-fix-scalar11-20261202/affected-verdicts/x86_kvm_corpus_20261201_164031_677736-post-9QcPeN.log.gz.
This is a context-representation issue in B.

The 14 process_event requests retain vfscalar16's native-task-address
classification in helper-offset/native-read.json and sleep-programs.tsv.
Their P calls bpf_get_current_task, adds 0xd50 and directly reads the result;
the stock helper prototype returns RET_INTEGER. The native read remains a
recorded refusal. The filter_arg requests retain the auxiliary-frame
refusals recorded by vfscalar13.

## Dependency state

queue-state.txt records the inherited context job (PID 99184) waiting for
its exclusive generator window at 2026-12-02T18:01Z. vfsmall16's stack job
(PID 97597) is in affected-generation; its whole_word_spills child is PID
103217. The context job's log and phase are under
/workspaces/kprog-raw/verify-fix-scalar16-context-20261202. Its committed
context-window.sh owns its generate, check and commit-or-remove sequence.
This task leaves those processes running. There is no new stock-verifier
verdict or production hunk from this task. filter_arg's retry depends on
the frame work being committed. Next: consume the context job's terminal
records, then retry filter_arg after that dependency is committed.
