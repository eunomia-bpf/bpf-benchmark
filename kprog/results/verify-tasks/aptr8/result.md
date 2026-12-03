# Next step

The requested restore/generate/compare/first-load step is complete and
landed at 376ecacb7a7ad378473eb194c0b082830bf8f3d1.
Receipt: kprog/results/verify-tasks/aptr8/.

Continue the five range requests post-3rjXmg, post-HV0meE, post-bTxmEa,
post-DtnFwf and post-rBe7PB from programs.tsv and refusal-context.txt.gz.
Start with kprog/verifier_shaping.py::Arm64RangeProvenance (pass 2),
append_bounded_copy (pass 4) and the arm64 memory macros. Their P locations
are 0xe58/0xc38 byte reads and 0x2fc4/0x1204 byte stores. Establish each
native branch and pointer-range fact before changing B; preserve genuine
checker refusals. P is frozen.

For post-BiOXhs and post-RuA1jG, start with readonly-source-evidence.json.
P stores at 0x748 and 0x17e8 target writable .bss symbol
alerted_find_vma_unsupported, byte 18 in a 19-byte section. Start in
load_rodata_blobs/render_program in
kprog/arm64/micro-prog/generate_micro_sim_proofs.py and the native-link
section metadata. Preserve source object writability and data semantics.

Keep analysis-capacity requests with alimit and compiler spill-storage
requests with aframe. The coordinator's next census incorporates the
landed source and retained per-program verdicts. No generation or guest
load remains active. The retained Spark worker and transfer server remain
idle for continuation.
