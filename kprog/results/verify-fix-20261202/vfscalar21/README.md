# Scalar-push verification continuation

Generator candidate e38ac0620c. Verification tool 270188eed92fbcc3152e253a90ba61b86371f2b1.
The retained Tetragon checks contain 117 programs: the affected check accepts one new program, and the application check accepts 16 new programs. Together they retain all 18 earlier acceptances and accept 35 programs.

The first load of the retained OTel and Tracee B gives OTel 5 accepted, 9 refused; Tracee 14 accepted, 127 refused, 26 awaiting generation. BCC 25, Cilium 64, Katran 1 also await generation. The program list preserves every pending entry.

OTel perf_unwind_hotspot stops at a generated B stack write at -528. OTel perf_go_labels stops at bpf_probe_read_user: R2 min value is negative. The prepared helper-length trial explicitly widens the existing u32 call operand to its zero-extended BPF register representation.

The queued filter_arg trial removed volatile pointer representatives. It completed with generic_kprobe_filter_arg refused at stack -784 and generic_retkprobe_filter_arg refused at -656; its edits were removed. event_execve generation at e38ac0620c stops in the backend with BPF stack limit exceeded.

Raw run directory: /workspaces/kprog-raw/verify-fix-scalar20-context-20261202. Missing generation records its committed source revision per input. Newly generated B are loaded once; retained verdicts are reused.

Continuation state: the missing-generation process is queued through gen.py while the existing vfsmall18 generator window runs event_execve MIR spill packing; armfix1 has an earlier writer request. The live job is complete.sh (PID 269712), output /workspaces/kprog-raw/vfscalar21-completion-final.log and phase /workspaces/kprog-raw/verify-fix-scalar21-20261202/phase. The prepared helper-length-window.sh has not run. After the all-program receipt completes, run that trial for perf_go_labels and retain its application check. perf_unwind_hotspot still needs the frame work.
