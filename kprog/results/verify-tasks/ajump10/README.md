# arm64 Tracee bounded fill iteration

The named cohort is post-djjiwy and post-zxoS6w. The retained baseline from ajump9 is Tracee accepted 0/2, refused 2/2. Application-wide totals belong to the coordinator census.

Candidate 9641475f5c restores the prior source-bound copy refinement and selects fill width from the remaining count. Each generated B differed under bsame.py from its most recent retained B, obtained a first-load claim, and received one stock-checker load in a 16 GiB arm64 KVM guest on Spark1. Both verdicts are indexed. post-djjiwy stopped at B4808 after 16,777,217 processed instructions, with stack 448+24. post-zxoS6w stopped at B3839 after 16,777,217 processed instructions, with stack 440+24. The changing fill offset appears at the iterator boundary in instruction-evidence.json.

Candidate b78677d4ca derives byte-store offsets directly from the finite numeric iterator. The source maximum makes its mask an identity for every actual index. Both fill variants matched memset, surrounding bytes and the helper-clobber marker in 131,072 semantic cases each. Python syntax checks passed for the restored generation modules.

The design basis is validation step 2's faithful interpreter specialized to P. Production changes are the arm64 rendering call, bounded-copy shaping, bounded-fill macro and freeze-opening evidence. The patch has 55 production additions and 14 production deletions across three source files, plus three freeze-opening rows, relative to its initial master. The byte variant removes five lines from the first candidate.

The byte variant uses fresh gen-v4 objects, bsame.py comparisons and vindex first-load claims. Its raw artifacts, logs, identities and results are under /workspaces/kprog-raw/ajump10/. The source and verification-tool commit are recorded per candidate. result.md states completion or the exact continuation.

After the fill reaches its exit, assess the source-bound copy address corresponding to the earlier post-djjiwy B14327 using the resulting checker evidence.

The byte variant b78677d4ca generated two different objects under bsame.py. Each obtained a first-load claim and one 16 GiB guest load. post-djjiwy stopped at B4494 after 5,242,515 processed instructions, stack 448+24; post-zxoS6w stopped at B3657 after 4,944,300 processed instructions, stack 440+24. Both reached 65,537 jumps. records-v4.json and instruction-evidence-v4.json retain these verdicts and BTF source mappings. B4494 maps to a native ARM64_OP_LOAD into X11 from X8, source line 8693; B3657 maps to ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(4095), source line 10842.

Tracee named cohort remains accepted 0/2 -> 0/2 and refused 2/2 -> 2/2. Both candidates were saved, with no production landing. Four changed objects received four indexed verdicts, with no load errors. The saved patches are /workspaces/kprog-raw/worktrees-saved/kprog-ajump10-20261205T164151Z/. The task worktree was removed, and generation, guest loads and collection completed.
