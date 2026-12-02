# Scalar loop ranges, 2026-12-02

The translation carries the guarded low word through a pointer-typed PHI
only when every external definition in its PHI cycle is a zero-extended
32-bit scalar. Actual pointer inputs keep their original representation.
The context-displacement trial is retained separately in context-trial.md.
Its candidate was removed after the checker reached a later scalar read.

The 15 selected programs were generated and loaded before the changes.
The affected program was checked first, followed by every OTel program. Final generation covered 290 distinct inputs, followed by
separate loads for all 388 programs. The three requests without recorded
P stay listed in verdicts.tsv. Generation used at most two workers on
CPUs 14-15. Final loads used two one-vCPU, 3 GB guests with two concurrent
loads each and recorded map shapes. All accepted programs in the retained
baseline plus vfscalar3/vA remain accepted. counts.tsv gives full counts;
selected-counts.tsv gives the 15-program comparison.

Seven selected Tracee programs retain raw reads through the scalar result
of bpf_get_current_task. Their native instructions are retained in
tracee-native-reads.json. The arena-end read, absent legacy tracing argument,
and jump-sequence refusal remain recorded. The cgroup-SKB entry ABI
correspondence and event_execve B stack representation remain open.
programs.tsv gives the classification and checker error for every selected
program. native-evidence.json retains additional native instruction sites.

source.txt names the parent commit and verification binaries. applied.patch
records the candidate source difference, and binary.txt identifies the rebuilt
packet-bounds executable. objects.tsv identifies each B, proof, native P,
and generation input. The source hunks and all checks were in one exclusive
generator window. The checker, loader, kernel, and native P were unchanged.
The per-program verdicts and complete verifier logs are in verifier-logs.tar;
selected-before-logs.tar retains the selected pre-change loads.
Raw products and scripts are under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/.
