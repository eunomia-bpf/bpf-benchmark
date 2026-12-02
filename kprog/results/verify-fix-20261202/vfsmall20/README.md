# Native auxiliary stack read sets

The candidate records possible native memory-load offsets, POP offsets and saved
return-PC offsets. It retains an auxiliary value only at a possible read offset.
An unknown read retains every possible written cell. Native byte storage and
native instructions keep their existing representation. The design sentence is
in kprog/docs/design.md: a faithful ISA interpreter is specialized to P and the
resulting B is checked by the stock verifier.

The vfsmall18 lifetime trial ended with the source restored. Its six programs
had five checker refusals and one generation error. The vfsmall19 read-set
candidate was rebased on the current shared generator for this trial.

The first two newly generated B objects have direct stack depths 544 and 320
bytes for trace_security_socket_accept and cgroup_bpf_run_filter_skb. Their
preceding e38ac0620c objects have depths 576 and 608 bytes. The new stock-checker
verdicts are a write at stack -520 and a scalar memory access, respectively.
All loads use kprog/verify; verification-tool.txt identifies that tool's commit.

counts.tsv gives the preceding census and the programs checked on this candidate.
The baseline table records each preceding generator and any pending entries.
New-B checked counts distinguish completed application checks from remaining
applications. programs.json and logs.tar.gz preserve the per-program results.
Raw products are under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall20/readset.

The read-set change is committed as 5703027559. The Tracee application check
accepts 17 of 167 programs, retaining all 17 preceding acceptances. The remaining
applications are being generated and checked outside the writer window.

indexed-read-analysis.json records the four unknown reads in the retained
kernel_write_magic_return native proof and their incoming edges. A subsequent
candidate derives native index bounds from zero extension and a bounded copy
loop. Its eight control cases, including modified counter instructions and
additional control-flow entries, are recorded in index-bounds-check.log.
