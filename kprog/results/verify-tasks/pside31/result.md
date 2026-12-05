# Result and exact continuation

Blocked proof step: 88-parser remains open. Families: 6 proved, 9 open,
0 failing. No other family was taken. Tracee x86 acceptance 0/2 -> 0/2;
Tracee arm64 0/2 -> 0/2. Production changes, generations and loads: 0.
All sixteen retained artifact digests match pside30. No live jobs or claims.

Concrete blocker: in the retained arm64 vmlinux, the set declared for
bpf_dynptr_from_skb contains numeric ID 69311, whose same-ELF BTF name is
bpf_dynptr_set_rdonly. The intended name has ID 69300. The selected arena
members show the same observed +11 discrepancy; no global offset rule is
asserted. Direct raw-BTF decoding, symbol-value extraction, source declarations
and predecessor hash comparisons reproduce this fact. These entries do not
establish the intended named-function callback surface. This receipt neither
attributes a cause nor establishes a running-guest mismatch.

Exact next step: resolve the retained arm64 executable/table/BTF binding before
using the pside30 candidate inventory as an admission premise. Start from
pside31/evidence.json target_consistency_audit and the raw audit.py that reads
/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux. The separately retained
/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin matches
its .BTF; that inputs directory contains only the BTF file. Compare provenance
and table construction against the actual retained guest Image and matching
ELF if available; this step needs no program generation, verifier load or
kernel rebuild. The selected x86 sets agree with their source declarations.

Then resume the same 88-parser family: compose the fresh cloned header's
parse_msg/stream_verdict/observation callbacks with all independent header
origins until the PASS bit0 OR or redirect clear. Start at source_evidence
and inherited producer_families in evidence.json, plus the pside30 transition
and callback body records. Classify this family only with a complete exclusion
argument or a concrete admitted history. No pointer fact is justified yet.
No production commit or landing is required for this evidence-only result.
