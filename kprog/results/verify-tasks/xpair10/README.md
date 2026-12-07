# xpair10 / xpair11: x86 word-copy induction congruence

The retained post-8wjan3 B reaches the checker processing limit after 16,777,217 instructions. The completed whole-run diagnostic uses the xframe132 counters with the xframe136 setup. It preserves the indexed verdict and supplies one diagnostic capture; this continuation starts no diagnostic load.

The P0x218e–P0x21a2 copy loop accounts for 14,080,385 directly attributed visits (83.9256%). P0x2194 contributes 5,028,525 visits and P0x2190 contributes 4,358,068. Other recognized word-copy loops contribute 40–73 visits each. Exact reconstructed source-line/text matches receive native attribution; unmatched records remain unmapped. The terminal record is B50855 at P0x2190, processed 16,777,217, frame 400 bytes, max states per instruction 4, total states 168,950. This is a processing-limit stop at a stack reload, rather than a semantic refusal of that native read.

The counter starts at zero and advances by eight. The existing count-derived identity mask now also clears the proven-zero low three bits (127 becomes 120 at this loop). The lowering preserves every reachable counter value and adds no runtime refusal. Focused checks cover 715 induction identities and seven negative cases. Design: kprog/docs/design.md specializes the faithful interpreter to P, compiles B, and submits it to the stock verifier.

Retained raw diagnostic: /workspaces/kprog-raw/xpair10/diagnostic/. Histogram mapping and loop evidence: loop-evidence.json. Compiler intermediates live under /var/tmp/kprog-tmp/xpair10/.

Candidate fd7d0f28d3 adds 6 lines and removes 2 across the induction mask and its freeze evidence. Restored candidates are 6de2183cd4 (word-copy bounds, 269 additions/16 removals, including 47 focused test lines) and 8ef78e704b (one freeze-evidence reference). Generation took 83.9 seconds. The selected frame remains 400 bytes; the default frame candidate was 552 bytes.

bsame reports `different: sec raw_tracepoint/trusted` against the retained xpair9 B. The index claim returned 1 (reserved), authorizing one first load. That load refused after 16,777,217 processed instructions at B50855/P0x2190, frame 400 bytes; index add returned 0. The first stop remains a processing-limit stop at the native record P0x2190. No new semantic refusal is recorded. Verification source identity is recorded in verification-identity.json. This continuation generates and loads only post-8wjan3; post-jFjsww retains its earlier record.

Tracee named counts: 0/2 before, 0/2 after. The recorded x86 census remains 299/385; this task runs no census. No production candidate is landed because the named requests gained no acceptance. The candidate chain is saved and its task worktree is removed.

Next step: on current master, restore the saved candidate chain and restructure the measured eight-byte copy loop so its invariant source/destination tag dispatch is outside the repeated body, preserving the original ordered loads/stores, count-derived bound, exit register values and flags. Focused checks should cover those effects before generating post-8wjan3; compare with the latest retained B and load only a changed B once. The diagnostic identifies the loop, and the congruence identity alone leaves the processing-limit stop unchanged. No further diagnostic capture is needed for this retained B.

Saved candidate chain: /workspaces/kprog-raw/worktrees-saved/kprog-xpair10-20261207T002237Z/. No background job or pending claim remains.
