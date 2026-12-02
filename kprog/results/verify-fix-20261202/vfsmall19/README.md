# Auxiliary frame read analysis, 2026-12-02

The retained vfsmall17 B objects have frame depths 584, 584, 600, 568, 584
and 3504 bytes for the six entries listed in frames.tsv. Their hashes are
recorded. These are retained-object inspections; this task generated and
loaded zero new B objects. counts.tsv retains the complete e2bca3af99 census
in both columns: 96 accepted of 388 programs.

The native-proof analysis records memory-read offsets, explicit POP reads
and saved return-PC reads. Three magic-return entries contain indexed copy
reads whose addresses remain unknown in the existing offset analysis.
kernel_write_magic_return uses a stack base at -104 for these copy reads;
its native instructions and incoming states are in unknown-reads.log.
These unknown reads retain the complete possible auxiliary cell set.

trace_security_socket_accept, cgroup_bpf_run_filter_skb and event_execve
have finite read-offset sets in this analysis. read-counts.tsv records
33, 20 and 48 aligned known read offsets respectively. readset.patch is a
draft that retains possible written cells which native instructions can
read, including POP and return-PC reads. An unknown read retains every
possible written cell. Native bytes and predicates retain their current
representation. The draft remains pending generation and stock checking.

The diagnostic source includes the concurrently held scalar-context
candidate. analysis-source.patch, source hashes and parent record those
inputs; both read diagnostics retain native proof hashes. The proposed
patch was prepared against committed source.

At handoff the scalar-context writer was generating the remaining corpus,
the scalar-frame window was queued, and vfsmall18 was waiting for its
exclusive lifetime window. queue.log records these states. The read-set
waiter was stopped before requesting or acquiring the generator lock;
handoff-state.txt records that handoff. The existing writers continue.
The vfsmall18 lifetime trial remains pending; its raw job is
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall18/cell-window.sh.

Next: read vfsmall18/cell-lifetime/{rc,frames.json,summary/verdicts.tsv}
after its window ends, then run the read-set trial in the shared tree.
The complete trial script, checks and packaging scripts remain under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall19. Resume with
readset-window.sh; it applies, checks and commits or restores inside its
own exclusive window. The native scalar-return-helper sites remain
recorded separately in vfsmall12.
