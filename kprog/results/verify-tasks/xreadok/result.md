# Result and continuation

The named historical !read_ok path is recorded with P/B instructions and checker state. Current master B received its first load and is refused at B254105 with R2 invalid mem access 'scalar'. Production changes: zero. Accepted named requests: Tracee 0/1 before, 0/1 after. The other applications were untouched.

Next step: trace the full-width pointer saved in native stack slot [rsp], restored to RAX at P 0x4e90 and used by the byte store at P 0x4ed5. Preserve the existing pointer value and type through its actual native stores and helper footprints. Establish the exact tag-erasure producer before changing the generator.

Start files:
- /workspaces/kprog-raw/xreadok/receipt/evidence.json
- /workspaces/kprog-raw/xreadok/current-destination-producers.txt
- /workspaces/kprog-raw/xreadok/current-refusal-window.txt
- /workspaces/kprog-raw/xreadok/current/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/ (trusted_x86.bpf.o, trusted_x86.proof.o, artifacts.json, gen.json)
- kprog/x86/x86_sim_local_bpf.h stack-value read/write and helper footprints
- kprog/verifier_shaping.py native scalar-copy and helper-memory shaping
- kprog/formal/c/VerifierLoopShaping.h copy and fill bindings
- Compiler intermediates for inspection: /var/tmp/kprog-tmp/xreadok/analysis/.

The current verdict is indexed. Compare any changed B with the current retained B using bsame.py, then claim its context before its first load. No background jobs remain. No new reservation is pending.
