aframe147: arm64 Tracee copy-tail emission trace

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and loads. Application totals remain with the coordinator census.

Measured cause: the copy-tail change reaches the measured stores. There is no different specialization or fallback to repair at those anchors. The restored candidate's full-request BTF records change all 12 measured store source statements from ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE, ...) to ARM64_SIM_L_STACK_WRITE(__a64_sp + 0x68 + (__u32)ARM64_SIM_L_READ_REG(ARM64_X9), ...), while every executable byte remains identical. The full-request source reconstruction matches all 12 candidate BTF source statements at their recorded line numbers. The plan selects the replacement at P0x32ec. Ordinary labels also remain in the generated source, but the measured store anchors belong to the selected replacement.

P0x3304 anchors: B10146, B10624, B10867, B12067.
P0x3318 anchors: B10390, B11288, B11521, B12310.
P0x332c anchors: B11108, B11197, B11705, B11927.
All 3,366 BTF instruction positions are equal between the retained and candidate objects; exactly those 12 BTF source texts change. The executable section has 28,410 instructions and SHA256 840f9fb90f956167e92c7c1596b9ba37050134be239ff8c230b2255957e0bc79.

The old emitter expands STORE_STEP -> MEM_WRITE_AT -> STACK_WRITE_TAG. MEM_WRITE_AT already selects the stack-coordinate arm for the known SP-derived base; the candidate selects STACK_WRITE_TAG directly through STACK_WRITE. Both then enter STACK_WRITE_OWNED. The observed identical executable bytes establish that this source substitution changes no compiled operation. In the restored source, STACK_WRITE_OWNED clears the touched word tags through ARM64_SIM_L_TAG_SET. Its nonconstant-index arm unrolls fixed tag-word accesses. The measured expansions retain repeated stores at frame offsets -208, -200, -192, -184 and -176; instruction-evidence.json records each store and source span. Their correspondence to individual tag-word updates is the next compiler-trace step, rather than another search for an emitter bypass.

Retained B at a29ac2f8321f962d915b2729f74561853518b971 remains refused. Candidate B at 5244693ff99860b1d476e76d666ce3c78032d51f is bsame-same, canonical digest 99dcb44ed740dd34a63cdd064561d60aeff2da3ff6cb51574aa97b49cc42158c, and reuses that verdict. Read-only index lookup: key 44f5c7be571e4e191a411d77ae3ca71428197936ea38ee27a31f7cdbaf644b74, task aframe142, matching_loads 1. Verification source/tool commit for the retained load is a29ac2f8321f962d915b2729f74561853518b971. Retained refusal: B25656 / P0x35f4, processed 16,777,217 instructions, frame 440 bytes.

This session restored the saved candidate chain in the aframe147 task worktree and traced its full request using the retained proof object. The four restored production files equal candidate 5244693ff9. It performed zero new B generations, guest loads, claims, index additions, production commits and landings. The aframe145 generation and aframe142 load keep their existing records. The candidate has no named-request gain and stays saved and dropped. No background job remains.

Exact next step: restore 5244693ff9 through wt.sh; trace STACK_WRITE_OWNED's two word-tag clears and per-byte writes through STACK_INDEX_OPACITY and TAG_SET at the 12 anchors above. Map frame offsets -208..-176 to their private tag words and determine which index/value identities the repeated fixed-word updates retain. Make the resulting semantics-preserving compiler change at that operation, retaining all native accesses, register updates, ownership and value intervals. Generate only post-TNNfTY under the generation-only 6 GiB limit, compare against retained B, claim/load a changed B once, and land on a named-request gain.
Blocker: the request retains its processing-limit refusal. The prompt's measured-cause endpoint is complete; a changed B and acceptance gain remain outstanding.

Evidence: instruction-evidence.json, trace.json, bsame.txt, index-lookup.json, and the trace.py / btf_rows.py / analyze.py scripts. Raw evidence remains under /workspaces/kprog-raw/aframe147; retained objects and logs remain under aframe142 and aframe145.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-aframe147-20261206T045832Z. The worktree was removed after the trace. No freeze-open change was needed because no new production change was made.
