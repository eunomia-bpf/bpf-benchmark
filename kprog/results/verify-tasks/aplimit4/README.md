# arm64 Tracee source-map interval evidence

Completed the named step by recording instruction evidence for both causes. Production changes: zero. Task worktree source was c9de3667f4; its unchanged worktree was dropped. The inspected P and retained B were generated at 744c416db4804c725155c5ecae719a9f1af564fd. programs.tsv preserves their original source and verification commits, B identities, logs, and verdicts. Both read-only shared-index lookups returned those retained refusals.

| Application and scope | Before accepted / refused | After accepted / refused |
| --- | --- | --- |
| Tracee, the two named requests | 0 / 2 | 0 / 2 |
| Tracee, inherited thirteen-request cohort | 8 / 5 | 8 / 5 |

Application-wide totals remain with the coordinator census.

For post-LZV15h, P looks up task_info_map at 0x60 and keeps its result in x22 at 0x68. At 0xa6c it sets x2 = x22 + 52. The native byte read at 0xa8c uses x2 + x9; x9 starts at zero, the guard at 0xa80/0xa84 allows 0 through 4094, and the backedge continues while the loaded byte is nonzero. The map value size is 200, leaving 148 bytes. The numerical source-map requirement is x9 < 148. The retained B refusal is B5183, maximum reported offset 4146.

For post-r9Lp3W, the existing-value path looks up proc_info_map at 0x50c, keeps its result in x21 at 0x510, and branches past initialization when nonnull at 0x514. At 0xf68 it sets x2 = x21 + 280. The native byte read at 0xf88 uses x2 + x9; its guard at 0xf7c/0xf80 and zero-byte backedge have the same 4095-position limit. The map value size is 368, leaving 88 bytes. The numerical source-map requirement is x9 < 88. The retained B refusal is B9201, maximum reported offset 4374.

The map-shape contract provides no terminating-byte guarantee for existing values. Under that contract, a nonzero remaining prefix lets P reach the value end before its counter bound. This is a static instruction argument, with no execution beyond a map extent. The destination guards at 0xa64 and 0xf60 constrain the destination position to 27899 and do not constrain the source counter. A source extent clamp would add a stopping condition absent from P. The lowering therefore remains unchanged and the two refusals remain recorded.

The relevant lowering is the map-to-map string-copy template at kprog/verifier_shaping.py:2338-2357, which preserves the 4095 limit and zero-byte exit. The path-copy iterator around lines 4036-4041 is a different shape. This distinction and both native instruction windows are in source-evidence.json and were shared with arange39 through its task directory.

Zero regenerations, zero claims, zero guest loads, and zero performance runs. No changed B exists for a bsame.py comparison. No production path or freeze-open entry was changed. The raw disassembly and index responses remain under /workspaces/kprog-raw/aplimit4/.
