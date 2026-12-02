# arm64 lowering refusal census

The retained arm64 baseline identifies 33 Tetragon B-frame refusals, 16 Tetragon filter-map range refusals, 16 Tetragon exploration-limit refusals, two OTel stack-map address refusals, and 17 Cilium refusals. baseline-classification.tsv records each request and the inspected native or generated instruction evidence.

The Tetragon action entry masks its filter index to 0x7ff before indexed map reads. The retained B later adds an unconstrained scalar to filter_map. Cilium has 12 context stores through trusted_ptr_sk_buff: mark is u32 at physical byte 168 and tc_index is u16 at physical byte 134 in the target arm64 kernel BTF. Four Cilium native entries check the linear packet length before packet access; B reports packet range zero.

OTel perf_unwind_stop B instruction 5912 forms stack-map plus user address before instruction 5913 checks stack tag 4; the observed tag is scalar 0. Cilium tail_handle_ipv4 B instruction 3153 adds a stack-map pointer to a map pointer tagged 5 while adapting a helper argument. The helper-argument source already selects the raw pointer for these tags. These two patterns identify speculative B address formation outside its source tag branch.

The classifications describe lowering defects and do not admit a native program. Each proposed repair still requires newly generated B and stock-checker loads. before.tsv records the existing verdicts; pending Tracee requests remain pending.
