# Small refusal groups and kernel-version input, 2026-12-02

The verification runner resolves the virtual LINUX_KERNEL_VERSION extern with
libbpf when the recorded metadata omits its value. Explicit recorded globals
retain their recorded bytes. libbpf reads the version of the verification guest.

block_rq_insert's original verification.stderr records biosnoo.kconfig = 0x70000
and its one-argument block_rq_insert tracing target. Its independent verification
previously initialized the missing global to zero and followed the pre-5.11
ctx[1] branch. selected-identities.json retains the original log excerpt, map
shape, metadata hash, native object hash, and attach metadata. The corrected
guest records LINUX_KERNEL_VERSION bytes 00000700. The earlier absent-argument
classification in vfsmall8/programs.tsv and vfsmall10/README.md described that
zero-valued verification input.

The 15 requested native entries were regenerated through kprog/verify at the
source parents and packet-bounds hash in objects.tsv. Their per-program checks
accept two and refuse thirteen. selected.tsv records every program and its
remaining refusal. The OTel scalar-loop correction is retained from 66570b3f89.
The BCC context-displacement trial and the two SKB entry-layout findings remain
as documented in vfsmall10; the scalar-return helper reads remain documented in
vfsmall12. The bounded native Tetragon loop still reaches the stock checker's
jump-sequence limit. event_execve retains its B auxiliary-stack refusal and the
independent native scalar-return-helper read.

After the verification-tool change, the fidelity control loaded all 388 original
recorded B objects with real map shapes. All 388 verdicts match their recorded
verdicts: 92 accepted. control.tsv and control-logs.tar retain this run.

The current-generator B census uses the complete retained vfsmall8 B set from
66570b3f89. No later commit before this run changes its generator sources or
packet-bounds binary. The affected BCC application was checked first, followed
by all 388 programs. Counts are 94 to 95 accepted, with all 94 earlier accepted
programs still accepted. counts.tsv and programs.tsv retain the application
counts and all requests, including the three requests without native P.

The control and current census each load each B once in their respective run.
The fresh selected B objects each have their own single load. Checks used CPUs
14-15, two concurrent loads, and one two-vCPU 4 GB guest at a time. The stock
checker, native P, loader binary and kernel image retain their recorded hashes.
run-controls.sh records the replay commands. Full logs and verdict JSON are
retained in the three log archives. Raw outputs remain at
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall13/.
