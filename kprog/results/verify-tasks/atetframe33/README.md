# arm64 Tetragon current-source scalar storage

Tetragon named-cohort acceptance is 0/16 before and 0/16 at this receipt. Production commits and landed changes: zero. Both new full-width candidates completed one stock-checker load and were refused. Only post-BZEDvA and post-JJoagQ were generated; other applications retain their recorded counts.

| Request | Current-source packing | Scalar32 map | Full-width scalar map | Full-width rounded chain |
| --- | ---: | ---: | ---: | ---: |
| post-BZEDvA | 680 B | 608 B | 360 B | 384 B |
| post-JJoagQ | 680 B | 616 B | 368 B | 384 B |

Packing was adapted from b5c33d8399 to the current tag-write context. Full generation used the task worktree at base f6fea7c9a2, its own gen.py, the arm64 kernel BTF, two workers and separate 6 GB generation limits. Both generated objects contain one function, with no callee contribution. The previous 856-byte full-generation measurements stay at their original source identity in atetframe32.

The scalar32 and full-width experiments use these newly generated before-prologepilog MIR files. Lifetime splitting finds 1,678 and 1,691 components. The scalar32 map candidates move 1,297 and 1,301 components; the full-width provenance extension identifies and moves 1,481 and 1,492 scalar components. All four compilations succeeded. Each experiment differs from its packed input, and the full-width candidates differ from the retained atetframe32 map candidates according to bsame.py. observations.json keeps object hashes, comparisons and frame evidence.

The scalar32 deepest accesses are B17271 at offset -608 and B17489 at offset -616. These are object frame-access indices. Scalar32 candidates exceed the chain cap and were not loaded.

The extension propagates scalar origins across physical-register definitions, predecessor joins and spill-component reaching stores. Pointer and unclassified components retain local typed storage; full-width scalar accesses retain their load/store widths. A small dataflow fixture passed for a cross-block constant, a scalar reload and a symbol-pointer exclusion. The first analysis stopped on an extra physical-register number; the corrected inventory is derived from MIR, and only that failed extension step was restarted. Completed generation and scalar32 compilation were retained.

The full-width objects have 384-byte rounded chains. Their first-load preparation resolved recorded inner-map shapes and used vindex claim: both returned reserved. The arm64 guest completed both requests through the standard verification path outside the generation memory limit. Both refused verdicts were durably added to the shared index and their claims released. post-BZEDvA was refused at B553732 after 1,443 processed instructions; post-JJoagQ was refused at B553965 after 1,352. Both report R1 pointer arithmetic with >>= operator prohibited. The preceding typed local reload is a process_call_heap map-value pointer, copied through R7 and R4, incremented by 351 and then shifted in R1. observations.json retains the short instruction windows. This is the next static type-preservation issue exposed after reducing the frame. The new B keeps its refused verdict; no change was landed.

The design sentence for a later production integration is: 忠实解释器 I 与目标 ISA 真实语义的等价. The experiments change compiler-private spill representation. They add no source-level condition and change no checker, kernel, loader, timing path or paper.

Raw files, logs, contexts, candidate.patch and scripts are under /workspaces/kprog-raw/atetframe33. The task worktree and rebuildable intermediates are removed after the completed measurement and loads. Original and transformed MIR inputs remain compressed under the raw mir directory; candidate.patch preserves the source experiment.
