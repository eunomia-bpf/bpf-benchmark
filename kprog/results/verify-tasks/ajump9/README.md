# arm64 Tracee copy bounds and finite fills

The named cohort is post-djjiwy and post-zxoS6w from ajump2/requests.tsv. Before this task, Tracee named-cohort acceptance was 0/2 and refusal was 2/2.

Candidate 81598a275731e7630643087aae5ed8802e299cf5 restores the ajump8 fill changes and ajump7 source-bound copy refinement. It uses bulk-plus-tail iterator counts, an identity mask for the iterator index, and a shared bulk/tail decision for width and offset. Fill byte effects matched memset in 131,072 cases. Python syntax checks passed for both changed generation modules.

Both generated objects differed under bsame.py from their most recent indexed retained objects. Each received a claim. post-zxoS6w was refused at B4470 after 7,257,253 processed instructions, with stack depth 440+24 and 65,537 jumps. The first post-djjiwy load ended with status -9 and a guest OOM record. That attempt has no checker verdict. Its same-claim load in a 16 GiB guest was refused at B5998 after 7,189,760 processed instructions, with stack depth 448+24 and 65,537 jumps. Both refusals are indexed beside their exact B and request context.

Candidate 9a21abf6616601ee700b96133f52ee1f5064fac0 removes the remaining redundant fill length exit. Its iterator emits floor(length / 8) full-word stores and length % 8 single-byte stores, so every selected offset is within the original fill. The updated fill byte effects matched memset in 131,072 cases.

Production scope is the arm64 rendering call, bounded-copy shaping, bounded-fill macro, and freeze-opening evidence. Source P, the standard checker, loader and execution path retain their existing behavior. The design basis is validation step 2's faithful interpreter specialized to P.

Raw objects, manifests, identities, logs and guest archives are under /workspaces/kprog-raw/ajump9/. records-v2.json and instruction-evidence.json retain the first candidate's results. No performance runs were made.

Both objects from 9a21abf6616601ee700b96133f52ee1f5064fac0 differed from their preceding retained B. Each was claimed and loaded once in the 16 GiB guest. post-djjiwy was refused at B5999 after 6,910,847 processed instructions, stack 448+24; post-zxoS6w was refused at B4434 after 7,047,864 processed instructions, stack 440+24. Both reached 65,537 jumps. instruction-evidence-v3.json preserves the refusing instructions and nearby scalar states.

Tracee named cohort: accepted 0/2 -> 0/2; refused 2/2 -> 2/2. Application-wide totals remain the coordinator census's responsibility. The candidates are saved rather than landed. Four changed objects received checker verdicts; the additional OOM-terminated attempt remains a load-error record.

Next: restore the saved candidate and remove the remaining bulk/tail state distinction at B5999/B4434 while preserving the native fill bytes, register clobbers and exits. Start from verifier_range_shaping.h, verifier_shaping.py and instruction-evidence-v3.json. After the fill reaches its exit, assess the source-bound copy address using its own resulting checker evidence.
