# Arm64 Tetragon release-value identities

The sixteen named Tetragon requests retain 0/16 accepted before and 0/16 after. programs.tsv preserves their existing source identities and verdicts. This session generated zero B, compared zero new objects, made zero checker loads and reserved zero claims. Retained B at e6c3491281 has a 696-byte frame in both representatives. The task worktree began at eb20a757b9 and has no production edits.

| Request | Release spill definitions | Later loads | Stable root | Peak release bytes |
| --- | ---: | ---: | --- | ---: |
| post-JJoagQ | 24 | 38 | 64-bit spill at -200 | 192 |
| post-BZEDvA | 24 | 38 | 64-bit spill at -200 | 192 |

Each identified value equals the root plus one of 47, 63, 71, 79, 87, 95, 103, 111, 119, 127, 143, 151, 159, 167, 175, 183, 191, 199, 207, 215, 223, 231, 239 and 247, modulo 2^64. affine-summary.json.gz gives the defining store, root load and expression of each slot. Its predecessor/successor slices show zero root writes between each root load and the reported peak. lifetime-summary.json.gz follows each definition until any overlapping spill overwrite; all 38 reachable loads per representative precede any intervening root change. The retained pointer audit isolates direct spill cells from indirect stack addresses.

These identities establish a concrete rematerialization candidate for 24 definitions. They do not measure a smaller frame: physical slots may also hold other definitions, and the exact all-access live-byte minimum remains unresolved. The prior direct spill bound is 464 bytes and the prior whole-object may-live peak is 640 bytes (atetframe14). Their recorded results remain with their original model and B.

The new finite scalar analysis follows isolated spill cells, arithmetic, masks and branch predicates before refining the 699 indexed object additions. Partial-width comparisons preserve unknown upper bits; nonzero-offset arithmetic and relocated wide immediates produce unknown scalar values. Values beyond a 256-element domain also become unknown. The subsequent alias analysis falls back to the full addressable object whenever finite offsets are unavailable. validate.py.gz records 26,413 passing scalar-domain checks in validation.json. These checks exercise the offline model; they are not checker loads.

The scalar/index analysis continues in the background on the PVC. Its results are not yet recorded as a refined bound. Raw scripts and logs are under /workspaces/kprog-raw/atetframe15/. The implementation step remains open: inspect the completed indexed ranges, then implement faithful recomputation or reuse, measure both representatives, compare newly generated B against retained B and load each changed fitting B once through the verdict index. No timing or performance runs were started.
