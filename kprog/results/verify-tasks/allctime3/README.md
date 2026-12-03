# arm64 MIR metadata compaction integration

Session 2026-12-03. Production candidate c48aec208e adds 85 lines in
kprog/verifier_shaping.py. It is committed in the task worktree and awaits
completion of the post-7d0EC6 generation and load before landing.
The five new sample loads used kprog/verify at c48aec208e.
Baseline verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.

## Named-program counts

| Application | Before accepted / refused | After accepted / refused |
| --- | --- | --- |
| BCC, five named samples | 5 / 0 | 5 / 0, five fresh loads |
| Tetragon, post-7d0EC6 | 0 / 1 | 0 / 1, retained verdict; fresh generation active |

The BCC requests are post-80LhYn, post-OgtDO4, post-d5zFH7,
post-qyiA5g and post-xRmL2O. Their retained and regenerated B differ;
each regenerated B was loaded once. Their new verifier logs report
8, 7, 8, 8 and 8 processed instructions, respectively.
The retained post-7d0EC6 summary is refused, B0, invalid write to stack
R10 off=-592 size=8, processed instructions 1. This session has not
loaded the newly generated large B. Full application counts belong to
the coordinator census.

## Completed checks

The compactor preserves source-file identity, discriminators, inlinedAt
chains, types and asm-goto targets. It removes unreachable retained local
variables, flattens ordinary lexical scopes to their subprogram/file and
interns duplicate source locations. It is used by arm64 frame allocation.
The design reference is design.md step 2, the faithful interpreter's B
representation presented to the stock verifier.

Five fresh BCC generations were compared to standalone emission from their
same-source uncompressed ordered MIR. bsame.py reports same for all five:
instructions, relocations, maps/data and BTF types match. func_info and
line_info records match when source-file availability is the same.
The service emits while cache sources exist and removes those sources
before standalone re-emission; its line source-text strings therefore
contain text where both standalone objects have empty strings. File names,
line/column values, instruction offsets and function records match across
all emissions. comparisons.json inside evidence.json retains each result.

The retained post-7d0EC6 ordered MIR, generated at 13f85224a129f6fa98674ac106ba3cf37ad5d07b,
has 677,444 metadata nodes and 115,986,839 bytes. The production compactor
produced 14,833 nodes and 49,298,673 bytes in 3.6628 seconds.
llc-18 emitted its object in 144.1210 seconds, exit 0. That object has the
same bsame.py digest as the previous session's emitted object:
7346351302d43becaf97ebefa323b7fe20d0c19d3a3048eff0f0a2c576fe27b2.
Its machine bodies and nondefinition text with resolved source locations
match the input, and all 164 asm-goto target markers remain.
The source-file/discriminator/inlinedAt/string-preservation and idempotence
checks passed. One earlier compact-only diagnostic was stopped at 50.5451
seconds and its return code and command are retained in evidence.json.

## Exact next step

Preserve /var/tmp/kprog-worktrees/kprog-allctime3 and the running generation.
Poll /workspaces/kprog-raw/allctime3/gen/*post-7d0EC6/gen.json.
The launcher is PID 1719184; checkpoint.json records its current child.
Raw generation log: /workspaces/kprog-raw/allctime3/generation.log.
When generated, run raw allctime3/pack-ready.py, which compares retained
and candidate B with bsame.py before packing a changed B. If same, retain
the existing verdict. Otherwise run laptop cx/allctime3/transfer.ps1
with Windows OpenSSH/scp to spark1; the existing 2 GiB guest and its driver
at /home/yunwei37/kprog-verify/allctime3 await batch-002. The first batch's
sent/received markers already exist. Read the new vlog.py one-line summary.
Then update the receipt, commit with plain git commit in the worktree,
and run wt.sh land allctime3 after the requested checks complete.
Existing cohort processes were preserved. No infrastructure blocker was
observed. Production landing and the fresh large-program verdict remain.
