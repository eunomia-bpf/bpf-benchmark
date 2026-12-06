# Tetragon source-relative map transport

Candidate `98dacc53ed6cc98f523c62184833666aa6343f38` restores the saved
pointer-cell stack and adds context-sensitive map-origin transport. It follows
internal calls and returns, models exact stack cells, joins relative extents,
invalidates overlapping stores and helper writes, and refines the successful
unsigned comparison edge. Six focused tests pass, including helper-write and
overlapping-cell invalidation and a compare-register overwrite.

On the retained post-JJoagQ P (3,125 instructions), analysis reaches 4,729
context/instruction states. Both contexts at P0x2fdc carry the nonnull
process_call_heap origin from lookup P0x30. The joined x8 interval there is
[144, 6291]; x2 at P0x2fe4 is [152, 6299]. The latter agrees with the configured
allocator arithmetic recorded in atetframe76. call-spill-transport.json records
the per-context arguments and spill cells; interval-transport.json records the
joined states. This closes the measured relative-origin loss.

Absolute address facts remain separate compiler inputs. The current production
map binding supplies only native_symbol, value_offset, map_type and value_size.
The candidate leaves ADDS/PL/TBZ ordinary lowering in place: map_high_bit_proven
returns false until the image/configuration allocator premise is bound. It adds
no runtime checks or source refusals. The target image/configuration evidence
and arithmetic lemmas remain in the atetframe76 receipt.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | retained frame group from atetframe69 | 0/16 | 0/16 |

These scopes overlap. No other application or queued request is generated or
loaded. Counts remain the retained verdicts while generation runs. Retained B
at 5d8324c98e049a00ae456673f9b3b2c090f46cec is refused at B33804 after
702,715 processed instructions, frame 504 B; verification source is
c65d03ba6587a59916d4e33853e8757c12664b10. No new checker verdict is recorded.

One generation is running from the committed candidate, with a 6 GiB virtual
memory limit applied only to generation. PID 338534 writes generate.log and
generate.rc under /workspaces/kprog-raw/atetframe79. Completion PID 349930
compares the result with the retained B using bsame, writes retained-comparison.txt,
and then saves/drops the task worktree through wt.sh. Expected finish is about
2026-12-06 02:34 UTC (the retained generation took 412.5 seconds). This session
makes zero claims and loads. A same comparison retains the earlier verdict and
requires no load. A different comparison requires a context, vindex claim and
one Spark load; retained and busy claim outcomes require no load.

Next: read completion.rc, gen/.../gen.json and retained-comparison.txt. Finish
one changed-B load under the shared claim protocol if needed. Then restore
98dacc53ed in a fresh task worktree and bind the explicit image/configuration
allocator contract in compiler inputs and cache identities before enabling
full-address predicate folding. Preserve the established source-relative facts.
Land only after the named request gains, then generate the other fourteen
requests still lacking retained acceptance. The unimplemented absolute-target
binding remains the outstanding implementation step.
