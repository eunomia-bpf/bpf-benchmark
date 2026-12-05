# arm64 copy reindexing evidence

Source inspected: master 02100f5bf2. The task restored the four-line tag-packing change from 312d7e2761 in its task worktree. No production change landed.

Retained acceptance counts for the named cohort: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. retained-verdicts.tsv keeps each refusal with its generating source, verification source, B, request context, instruction and log. The two representative rows retain the 312d7e2761 verdicts; the other rows retain their earlier source-specific verdicts. No B was regenerated or loaded in this step, and no verdict-index claim was created.

The arithmetic/access-order model covered 4097 remaining values, 32770 update boundary cases and 1052672 ordered memory transactions, with zero trace mismatches. It preserves the native 8/4/2/1-byte load/store transaction order. The update-count domain is unsigned 32-bit. The two cases n<R and n>=R give c=n+1 and c=R respectively, proving 0<=c<=R; boundary cases exercise the native word and doubleword subtractions.

The copy region has 28 instructions: P 0xcbc-0xcc8 and P 0xd3c-0xd98. Its single external incoming edge is 0xcb8 -> 0xcbc. Its three outgoing edges reach 0xcec. The syntactic live-out scan found no reads of x8, x9, x10, x11 or x14 before their definitions or the next caller-saved clobber. These are the registers modified by the region. The region and scan results are in evidence.tar.xz.

The representation selected for the next implementation is an absolute source offset starting at R and ending at 4096, retaining the existing zero-length case for R=0. Each bulk operation tests cursor+8 against 4096; the remainder keeps 4/2/1-byte operations in the same order. Destination offsets remain cursor-R. The local guard pass cannot obtain this representation by changing a compare alone.

Remaining implementation obligations: prove the stack-slot relation at the region entry with all reachable writes and call effects; preserve NZCV/fault behavior; retain the existing map/scalar dispatch; express source and destination offset bounds in generated B. The trace model covers arithmetic and access order, while these obligations require integration with the specializer's control-flow and tag representation.

The restored worktree was dropped and its patch saved at /workspaces/kprog-raw/worktrees-saved/kprog-arange35-20261205T095454Z. All raw evidence is under /workspaces/kprog-raw/arange35. There are no background jobs or outstanding load claims from this task.
