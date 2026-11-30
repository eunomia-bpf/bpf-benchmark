# Fixed-load memory semantics (2026-11-30)

The BPF-only fixed-load branch used `bpf_probe_read_kernel` and discarded its error. Native and Clight fixed loads instead perform a direct access. The replacement removes that branch and uses the existing width-preserving direct primitive for B as well. No runtime guard, kernel, native-P producer, performance setting or benchmark framework changes.

`make -f kprog/results/fixed-memory-semantics-20261130/Makefile check` passes: 10 generic accesses, 20 fixed accesses, 12 MOVX accesses, dynamic and out-of-signed16 displacement cases, three actual-instruction mutations and 40,260 host byte-oracle cases. The checker now requires direct memory operations rather than accepting a helper-shaped access trace. Clight and host preprocessing before/after are byte-equal (preprocessing.json and retained raw .i files). Production header shrinks by 43 lines; the matching checker/fixture changes also reduce code.

This closes the fixed-load B/Clight implementation mismatch only. It does **not** establish soundness of the whole generated B or resolve the Tetragon RIP=0 fault.

Previously launched controls at raw `/workspaces/kprog-raw/perf/fixed-memory-semantics-20261130` were already finished when this continuation collected them. The LSM selection attempted/submitted 10: 8 generation failures and 2 installs; the annotated negative was still installed and was not executed or attached. Thus nullability remains unresolved. The XDP positive control generated B but its stock verification was rejected for a typed-context field-width access; original P ran only through the existing evaluation fallback and returned 2. The fixture assertion then stopped before TC. Neither control is a checked pass. No negative submission or fault reproduction was launched in this continuation.

Full earlier logs and captures remain at their original raw paths. `collected-controls.json` records stage counts without treating process completion or installation as verification acceptance. Performance remains frozen at d29537538491. Spark package readiness is packaging evidence only; hardware acceptance remains with the coordinator.
