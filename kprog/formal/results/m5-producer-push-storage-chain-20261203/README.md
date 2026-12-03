# PUSH storage and complete-library migration continuation

Baseline: d5045d1facfba789ccad4c42b64c9b084a9b43ef. Receipt source head: d4c0994684c131011571884e1e3ad3c6b874f137.
Runtime production changes: 0 lines. Proof changes: +682/-311.
90 committed proof source files have matching successful current-source compiler receipts.

## Completed proof steps

PUSH storage selection uses the original width-return temporaries 25/39 and selector temporaries 40/41. Actual cache reads/stores use temporary 231. Loss checking uses temporaries 220/221. Current producer resources carry the shared Mint64 word at source row 8 and the pointer target at row 7 through cache writes, local freeing, header preservation and actual SUB allocation/read sites. The producer header has 19 source rows and size 184; context fields start at 152, with offsets 152/160/168/176/177.

Instruction-local PUSH composition uses the actual volatile CC.Step2 transitions and the original empty trace. The release storage, full-width/partial leaves, flag tails, caller/native wrappers and all XOR register cases retain shared-word witnesses and real typed-memory frames. Generic release statements expose nonvolatile metadata, tag/cache separation and tag ownership where needed by their current callees. Actual caller ownership supplies the tag-word frame; no new provider law or arithmetic assumption is introduced. Pointer-valued unsigned-long ADD stays at its imported boundary.

AArch64 input, scalar writer, scalar reader and branch helper name exclusions use bounded kernel-checked name segments. Later byte/half/LDP continuations reuse those same exclusion theorems. Every public type/axiom query log retains its complete statement and imported assumptions.

## Commits

- 26d96dee8510493d76b544ef51539f98c0937870 Align PUSH storage selector proofs with current source temporaries
- 20703c179db97458812b3447d116143c8ae1e49a Carry shared tag-word resources through actual PUSH cache execution
- fec1727ccf2c210eb507ac7a386a95222eb16e64 Compose PUSH completion and local execution with shared-word volatile steps
- 29b8deb0d7d6a626327a5e673e27ab174201553a Preserve current producer header and shared-word resources into SUB allocation
- 63f7e6781873364fdd7fabd41ec348d169ce4106 Migrate SUB reader-site definitions to current producer exports
- ad0bb307f8a4a46c15ffa4f5c2d9d63c99f7d40b Split byte-fault input-name exclusion into bounded kernel-checked segments
- 56a463525d21e109c9ac617877acb14b42a84bff Thread shared-word ownership and volatile resources through release storage
- d8fcaf5298086985a097383c1cb8a424b8622de3 Preserve shared tag words through full-width and partial RSP release leaves
- 534986ebcb47b66ef9db9afa2d9cd56a9b51b82b Align producer context offsets and source certificates with the shared-word header
- c0f33cd490140824e063b67b1f10ac216e1b5014 Propagate shared-word resources through qword dword and partial release paths
- b740c38b64b0909399e08c361dac3496aebaa4ef Align producer context address and entry proofs with the current export
- 1921f192788a8f1d1c91aee26c5234fb496e866e Share bounded helper-name exclusions across configuration continuations
- f4dcb0dc2bea1ac9f9f2d9a92d680c2fd9b328e5 Preserve shared tag words across logic flags and current context stores
- 729b311314ddc6c9717a912e9188d797764fe6b0 Derive shared-word frames from existing ALU caller ownership
- fc30e48d4f76a4879ce93fde971cb938a8c2f4b6 Migrate native release wrappers and header frame bounds to shared-word contracts
- c57ea46f6d3f5564f40d84e87c4ac4f25d79b701 Propagate current release resources through all XOR register cases
- e146369e7a20991b10808b345f27ac4ceecb9941 Keep producer layout definitions aligned with noncomputable source exports
- bc705e846b2b51878b2823b368ff32e2ee832afa Reuse bounded helper exclusions in second byte half and LDP continuations
- 91c24e76d0168d5eb682d7c527ed7ab6eb07cc28 Mark current producer ABI layout certificates noncomputable
- 0d6e8ab327defa646c359cb2a1d2d77f2ae2e049 Align PUSH store observation with the current cache pointer temporary
- d4c0994684c131011571884e1e3ad3c6b874f137 Align PUSH decode certificates with the current noncomputable source export

## Application source inventory

These counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private declarations.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4717 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

## Dependency scans and closure queries

The inherited full scan recorded 353 blocked dependents. Each scan keeps its own source/artifact evidence and compiler invocation records.

| Scan | Local modules | Successful build attempts | Failed modules | Failed or blocked | Reused modules |
| --- | ---: | ---: | ---: | ---: | ---: |
| scan-summary-first.json | 2168 | 11 | 3 | 342 | 1815 |
| scan-summary-second.json | 2168 | 18 | 7 | 321 | 1829 |
| scan-summary-third.json | 2168 | 12 | 10 | 303 | 1853 |
| scan-summary-fourth.json | 2168 | 126 | 8 | 195 | 1847 |
| scan-summary.json | 2168 | 121 | 3 | 34 | 2013 |

- final-public-closure: exit 0, 141 printed axiom closures; forbidden closure axioms [].
- public-1317: exit 0, 1317 printed axiom closures; forbidden closure axioms [].
- public-closure-v2: exit 1, 0 printed axiom closures; forbidden closure axioms [].
- public-closure-v3: exit 0, 49 printed axiom closures; forbidden closure axioms [].
- public-closure: exit 1, 0 printed axiom closures; forbidden closure axioms [].

Compiler runs use CPUs 16-19 and -j2 under the inherited 8 GiB process-PSS guard. Invocation JSON files record source hashes, source patches, outcomes and measured peak PSS. Raw output stays on /workspaces. Verification-tool tree at receipt source head: 4e6f7d2c60fdf6a0a61a16d28b57414745bc4d3f. Verifier loads: 0. Timing runs: 0.

## Exact next step

The fresh scan found the old temporary 211 in X86ProducerPushStoreObservation. It now uses the actual cache temporary 231 and has a matching successful compiler receipt. X86ProducerPushBoundary now compiles. X86ProducerPushDecode and X86ProducerPushNextCall compile after marking the actual decode source definition noncomputable; driver-decode1.log retains their receipts. The current new boundary is X86ProducerSubTemporaries: its first noncomputable migration is retained uncommitted in pending-source.patch, and the retry log records the kernel declaration mismatch at undefined_exact (line 45), where the produced reflexivity proof does not identify the cached undefined value. Preserve that in-progress proof file and continue from its current contents.

Monitor the existing finish-scan.sh process first: it waits for the active scan and invokes the 1317-query suite once. Read its completed receipts before starting another run. Then continue from KProgFormal.ClightRefinement.X86ProducerSubTemporaries, starting with /workspaces/repository/kprog/formal/results/m5-producer-push-storage-chain-20261203/logs/library-20261203T141805Z-KProgFormal_ClightRefinement_X86ProducerSubTemporaries-retry1.log, scan.py, run.py, compile.sh, FinalPublicQueries.lean and PublicQueries1317.lean in this directory. Inspect the active scan before starting another compiler for a module it owns. The scan artifact overlay is /var/tmp/kprog-tmp/formal68/lean; prepend a successor overlay and retain formal68 as its predecessor. Complete the dependency scan for all 2168 local modules, then run the 1317 type/axiom queries and ensure their closures contain neither sorryAx nor Lean.ofReduceBool.

Current process/handoff state: {"timestamp": "2026-12-03T14:33:36.056541+00:00", "running": [], "expected_finish_estimate_utc": null, "latest_scan_report": "/workspaces/repository/kprog/formal/results/m5-producer-push-storage-chain-20261203/logs/topo-events-20261203T141805Z.json", "unresolved": [{"module": "KProgFormal.ClightRefinement.X86ProducerSubTemporaries", "compiler_log": "/workspaces/repository/kprog/formal/results/m5-producer-push-storage-chain-20261203/logs/library-20261203T141805Z-KProgFormal_ClightRefinement_X86ProducerSubTemporaries-retry1.log", "later_successful_receipts": []}], "subsequently_compiled": [{"module": "KProgFormal.ClightRefinement.X86ProducerPushStoreObservation", "compiler_log": "/workspaces/repository/kprog/formal/results/m5-producer-push-storage-chain-20261203/logs/library-20261203T141805Z-KProgFormal_ClightRefinement_X86ProducerPushStoreObservation.log", "later_successful_receipts": ["X86ProducerPushStoreObservation-observation1.json"]}]}.
No external blocker is recorded. Full-library completion is determined by the final dependency scan and 1317-query receipt.
