# Tracee arm64 immutable size-table relation

Named Tracee requests: 0 accepted / 6 refused before; retained totals remain 0 accepted / 6 refused after. New verdict loads: zero. Whole-application totals remain owned by the coordinator census; the earlier atrframe1 receipt records 120 accepted / 34 refused. No candidate has landed.

The first measured relation loss is B9125 at P 0x1dbc, a probe-read call for the immutable type_size_table. B9117 scales the selector in 1..15 by four and B9121 adds the table offset 8. B9127 reloads a scalar in 0..4294967295, losing the selector/table-value relation. The retained failing path later carries index 48 into B9539/B9540 at P 0x1fcc, producing task_info_map offset 200. P's byte-tail site uses size 1, selector 6 and offset 152. instruction-evidence.json records the instruction states and immutable producer bytes.

A separate P path remains semantically declined: selector 14 produces size 88, x24 remains task_info_map+152, and the eight-byte copy at P 0x1f80 permits index 48, reading bytes 200..207. No runtime execution was measured. Every earlier indexed refusal stays attached to its own B and source commit.

Candidate dfd0421532 restores packed tags and the saved zero-test materialization, and represents immutable bytes by finite offset/width cases with exact little-endian values. Unrepresented addresses retain the original probe-read operation. The design contract is faithful interpreter specialization with target ISA semantics preserved. Production candidate commits remain in the task worktree; their acceptance is pending.

Python compilation and diff whitespace checks passed. A finite table unit check passed 288 offset/width cases, base dispatch and ordinary-read fallback. Initial generation at 1c17c2e4ca stopped with six compilation errors because the value barrier macro was unavailable in the arm64 source. dfd0421532 uses the existing arm64 identity barrier. Generation at that candidate is recorded in result.md. There are no guest loads or verdict-index claims from this task.
