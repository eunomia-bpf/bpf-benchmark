# Completed cohort, landed auxiliary-stack correction

The six production commits are listed in production-commits.txt and landed through wt.sh land aframe22 at 12709b2088e6ff368612aff8789231424e74fb35. The final production diff is +39/-10 in arm64_abi.py and verifier_range_shaping.h. Generation source and tool hashes for every request are in generation-records.json; the unchanged load tool is c6db3ef927932077af2c9cbe7b9507c483d222f9 (verify_guest.py 8991e944c9c63730bac0b60e84d43ad8ffc7a415).

All 49 requests generated and have a stock-verifier verdict. completion.json contains before/after per application, gains, unchanged accepted controls, distinct-B load count, and first-refusal classes. No accepted request was lost. Both task worktrees were removed; generation is complete.

Exact next compiler step: continue auxiliary read-set and storage-lifetime reduction for the Tracee requests in remaining-stack-refusals.json. post-TNNfTY refuses at B0, fp-520 size 8, processed 1; post-X3O2c5 refuses at B226, fp-592 size 8, processed 197. Start from their refusal text and gen-entry B, kprog/arm64/micro-prog/arm64_abi.py (collect_layout), and kprog/verifier_range_shaping.h (representative declarations). The B objects and compiler products remain in /workspaces/kprog-raw/aframe22/gen-entry and /var/tmp/kprog-tmp/aframe24-unique; the final three generations used /var/tmp/kprog-tmp/aframe25. A P-side defect is not established.

Separately, post-3JT6pR has moved past its frame refusal to B194578: buffer_heap_map value_size 4352, maximum offset 8183, processed 3860119. Its register/branch evidence is in post-3JT6pR-refusal.txt, and source mapping is in /workspaces/kprog-raw/aframe22/pilot24-btf-context.json.

Raw logs, B comparisons, source/input identity records, and transfer archives remain under /workspaces/kprog-raw/aframe22/. All newly loaded verifier logs are committed with this receipt.

Load identity audit: 21 loads covered 19 distinct B objects. Two cross-request loads repeated B already loaded for post-X3O2c5 and post-3almT5. Their separate request logs remain preserved. Before future loads, use bsame.py --digest across all retained requests, including different entry names; load-identity-audit.json names each digest and duplicate.

The task guest shut down cleanly; Spark driver.rc is 0. Both worktrees are removed and no generation or transfer job remains.
