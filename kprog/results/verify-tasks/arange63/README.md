# Arm64 range diagnostic recovery

Cohort accepted/total: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. There are zero production commits and zero new indexed verdicts. Both representatives keep their d41aeaec9291424f41b89e27e6cdf6ece281617c refusals at B12049 after 16,777,217 processed instructions. The 424-byte main and 32-byte helper have a 480-byte rounded chain.

The arange62 capture worker and guest have exited. Its 4 GiB guest killed verify-b for memory exhaustion; full-state.log was never written. previous-capture/ retains its guest and worker logs. This attempt produced no state histogram. Its Workspace server 31134 and postprocessor 32998 were observed still running and were left unchanged.

B12049 maps through retained BTF line information to generated C line 7807, ARM64_SIM_BPF_CALL_bpf_probe_read_user(), and P instruction 0xb64: bl 0 <bpf_probe_read_user>. The final log records consecutive byte stores and scalar reads at B12044-12049. This terminal position does not identify the most visited instruction or differing states; those measurements remain pending.

The replacement logging-only diagnostic uses a fresh arange63 directory and a 16 GiB guest outside the generation memory limit. It verifies the retained object's SHA-256 before launching and keeps its source commit, kernel and loader identities with the capture. It asserts that a state log exists and that the guest log contains no memory-exhaustion event before archiving. It changes no B, map context, program or checker. Five Python scripts passed syntax checking. Raw logs and outputs are on the PVC under /workspaces/kprog-raw/arange63; Spark files are under /home/yunwei37/kprog-verify/arange63.

The worker and guest were observed running. handoff.json records their identifiers, the transfer server, postprocessor and estimated completion time. This session reaches the running-job boundary in COMMON.md; compiler correction and landing remain outstanding.
