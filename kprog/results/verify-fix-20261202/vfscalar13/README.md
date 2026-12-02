# Native pointer preservation and B stack storage

The ten previously open Tracee raw-address sites are classified in
raw-address-classification.tsv and raw-address-notes.md. Nine obtain their
address from raw map contents at offset 0x7dd0, and one from entry context
field +0x68. Their canonical P hashes and native reads match the retained
vfmin5 records. No retained B was loaded again for this classification.

Three compiler candidates added PUSH/POP pointer representatives and checked
two newly generated Tetragon B programs each with kprog/verify, one stock load
per program and candidate. tag-storage uses ordinary packed tag words;
lifetimes uses ordinary pointer locals; sparse also removes the unused pointer
value initialization and clearing behind scalar tags.

| Candidate | generic_retkprobe_filter_arg | generic_kprobe_filter_arg |
|---|---|---|
| tag-storage | B5 stack write -528 | B6 stack write -528 |
| lifetimes | B5 stack write -528 | B6 stack write -528 |
| sparse | B6 stack write -536 | B6 stack write -528 |

All six loads were refused. Each candidate was removed inside its own writer
window. final-generator-diff.txt is empty. Each trial directory preserves its
source parent, packet-bounds binary hash, candidate patch, B and native-proof
hashes, generation record, request list and compressed stock-verifier logs.
The three raw directories are /workspaces/kprog-raw/verify-fix-scalar13-20261202,
/workspaces/kprog-raw/verify-fix-scalar13-lifetimes-20261202 and
/workspaces/kprog-raw/verify-fix-scalar13-sparse-20261202. Generation used two
workers on CPUs 8-15; each guest used two vCPUs, 3 GB and two parallel loads.

The affected-program checks stopped the candidates before application and
corpus checking. No production generator change was committed.

counts.tsv retains the assignment's vfsmall8 census (94/388) and the current
vfsmall13 census (95/388). BCC changes from 20 to 21 accepted in the separate
verification-input correction 8991e944c9. This task measured the six candidate
loads only; it adds no acceptance to either full-corpus census.

Next: reduce pointer-cell and compiler spill storage below the B frame limit
while retaining PUSH/POP values, then check the 34-request Tetragon class,
Tetragon and all 388. The ten raw-address cases remain native-side records.
The following two retained trial outcomes identify subsequent compiler work.
vfscalar12's generic_kprobe_process_event offset representation stops at
B42316, 32-bit arithmetic on the private-arena map pointer. vfscalar11's
pointer sign-comparison candidate reaches B20101, bpf_get_stackid with scalar
R1. Both earlier candidates were removed. Neither has an application or corpus
acceptance result. The helper context's path-sensitive provenance remains open.
