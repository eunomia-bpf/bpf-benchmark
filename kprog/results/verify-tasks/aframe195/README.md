# arm64 shifted header guard landing

Landed `a9396ba5e1308cdceb74ba4e6798537207d3c524`. Task worktree `aframe191`
was rebased onto master, pushed and removed. Its three production commits are
`b997da8e65`, `eeeb03a14e` and `a9396ba5e1`; instruction-evidence opening commits
are `b37ad7ba5e` and `9e6a24b69d`.

Tracee requests `post-X3O2c5` and `post-dAr0f5` retain acceptance for bytecode
originally generated at `7aa64e2650`. Both fresh objects generated at
`1088f95793` compare **same** to their retained objects with `bsame.py`:
`29b01e6bc4d230d09f1ed46f3e3c605f67f5ee3331cf0b180774db994bf04c2f`.
The landed generator and generation driver have identical source blobs to the
compared candidate. Per-request generation took 154.4 and 151.5 seconds,
respectively, with two workers and a 6 GiB generation-process limit.

The index records one accepted load for this bytecode/context, performed by
`aframe191`; `post-dAr0f5` reuses that result. The retained log reports
12,911,846 processed instructions and a 440-byte stack. This task performs
zero loads. Source and verification driver for that load were `7aa64e2650`;
the two generation records and the original log paths are retained here.

The production changes follow the design's faithful ISA interpreter specialized
to the target. They preserve native comparison flags, branch outcomes and
address arithmetic while keeping the existing scalar interval through the
immediate address addition. `freeze-open.tsv` records the original instruction
evidence and opens this source through 2026-12-06.

Counts from the supplied census plus these two landed retained acceptances:
Tracee **137/169 -> 139/169**; arm64 **261/349 -> 263/349**. Other applications
retain their counts. This task adds no application-wide verification run.

Raw generation, comparisons, index lookups, instruction references and landing
log: `/workspaces/kprog-raw/aframe195/`. The two continuation patches are saved
there and their changes are already included in the landed head.

Next: generate only the still-refused `post-32eXpP` from the landed source;
compare with its retained object using `bsame.py`. Keep its recorded refusal
when identical. For different bytecode, claim the index key, perform its first
stock-checker load and add its verdict. Use the existing B5027/B5028 interval
identity evidence to guide any subsequent lowering change. The saved patches
are already landed and should be read as history. No background jobs or blockers
remain for this step.
