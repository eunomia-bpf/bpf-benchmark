# arm64 register-spill compilation choices

The five named Tracee requests were generated from source commit 5906dd48b07480d61ae8406d205ed9d607b1991f in the xspill worktree. The selected B retain that source and the exact compiler-option trial in each gen.json. The stock-checker loads used verification commit 508fd438b146880fc4b7de0b44b8087745cb7257; source and binary hashes and the Spark kernel image hash are retained in source-identity.json and identity.json.

Each request has measurements from MIR frame objects after prologepilog for default, enabled ilpmin, list-burr, source scheduling, machine-LICM/promotion/GVN-hoist controls, size-oriented splitting, rematerialization weights, and ilpmin plus size splitting. Supplemental measurements cover direct llc, spill sinking/hoisting controls and the basic allocator. All measurements use the same retained lowered IR for each request. The existing LLVM lifetime and storage representation is retained.

| request | default frame bytes | selected frame bytes | selected option | verdict | first refusal | processed |
| --- | ---: | ---: | --- | --- | --- | ---: |
| post-TNNfTY | 816 | 816 | default | refused | B0, fp-520, size 8 | 1 |
| post-X3O2c5 | 776 | 768 | list-burr | refused | B227, fp-560, size 8 | 197 |
| post-zxouP5 | 552 | 552 | default | refused | B187, fp-520, size 8 | 172 |
| post-RMTm3H | 576 | 576 | default | refused, retained index | B196, fp-536, size 8 | 181 |
| post-bVURI0 | 552 | 552 | default | refused | B210, fp-520, size 8 | 195 |

The four index misses each received one load in one Spark KVM guest. The matching post-RMTm3H B and context reused its retained verdict. Each changed B was compared with bsame.py before the index lookup. Each actual load was added to the shared index with its actual object, context and log. Input files and hashes were checked on the Spark before its guest started. The raw artifacts are under /workspaces/kprog-raw/xspill/.

The current trials have 0 accepted and 5 refused. The earlier accepted post-bVURI0 version and its recorded acceptance are retained separately in the shared index. Before and after this experiment, retained Tracee acceptances in this five-request cohort remain 1/5; no production change has landed. Each run and each compiled B retains its own result.

The compiler options measured here leave these B above the stock 512-byte frame bound. refusal-excerpts.txt contains the register state and branch context at each first refusal. The source P, kernel and checker are unchanged. No timing run occurred.

The x86 part of xspill remains active. Its raw generation and compiler-option logs are /workspaces/kprog-raw/xspill/default-x86.log and probe.log. Continue that part before choosing any production fallback. A production option change requires an accepted gain with no accepted loss among its affected B.
