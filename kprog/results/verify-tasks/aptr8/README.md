# Restored arm64 arena provenance and byte-copy translation

The named Tracee cohort changes from 5/36 accepted in the
20261203T200633Z census to 8/36 accepted. Gains:
post-1P8iCQ, post-3EoiYE, post-VOLYpk. All eight requests previously accepted in retained
task or census receipts remain accepted. Accepted-to-refused transitions: 0.

Source 9dfceca7a3cde7c87ed5780725d5a8ef99eb5008 generated all 36 B from unchanged P.
20 generated B match retained B under bsame.py and keep their prior
verdicts. 16 distinct B received one first stock-verifier load
each in the existing Spark KVM verification guest. Every result retains its
own source, program and log hashes in manifest.json and comparisons.json.
generation-records.tar.gz and checker-records.tar.gz preserve the full
generation and checker records used by this receipt.

The restored eight production commits change four files by +126/-27 lines.
Pass 2 preserves external task-object provenance and full-width pointer
addition. Pass 4 preserves byte tag masks and the immediate byte-copy
counter, ordered accesses, early zero-byte exits, final registers and NZCV.
Each commit names design.md's faithful interpreter requirement. P, the
kernel and the stock checker are unchanged. No timing run was performed.
source-scope-audit.json records the affected definitions; saved-source-
equivalence.json compares the arm64 definitions and range block with the
saved source. The retained semantic checks cover 256 byte-selection masks,
100000 tag words and 12289 copy cases. Python source compilation and
git diff --check against the starting commit passed.

programs.tsv names each refusal's B index, processed count, P instruction
and classification. refusal-context.txt.gz preserves short generated-source
and checker-state neighborhoods. Remaining classifications: {'analysis capacity; cause open': 18, 'P/B range cause open': 5, 'writable P .bss represented by a readonly B map; cause open': 2, 'B-side compiler spill storage': 3}.
The two readonly stores retain writable source .bss evidence; no P-side
defect is established for these or the remaining range requests.

verification-tool.txt identifies the actual driver and executable.
The first loads use the manifests named aptr8*-verification-tool.json.
The retained loader diagnostic-buffer record is loader-source-record.json.
The retained 20261203T200633Z full census records BCC 23/23, Cilium 26/27, Katran 1/1,
OTel 6/6, Tetragon 66/114 and Tracee 78/154, total 200/325.
The coordinator's census supplies application totals after this source lands.

Raw output: /workspaces/kprog-raw/aptr8/.

Landed production source: 376ecacb7a7ad378473eb194c0b082830bf8f3d1.
The landing-source-equivalence.json record confirms all 36 rendered C
programs and the arm64 range header block match the generated source.
rebased-production-commits.txt lists the eight landed commits.
