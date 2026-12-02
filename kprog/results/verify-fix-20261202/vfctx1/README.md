# x86 context, SKB entry and sleep-helper correspondence

sleep-programs.json maps all 14 generic_kprobe_process_event requests to
P's bpf_copy_from_user call at PC 0x46e, its 8-byte operand at PC 0x469,
and each retained B refusal instruction. Their metadata uses prog_type=2
and CONFIG_ITER_NUM=1. The native objects share one SHA-256; the retained
B objects have two SHA-256 identities. B-sleep-windows.json retains both
instruction windows. helper-contracts.json records the stock sleeping-helper
and legacy task-helper declarations. P initializes the sleep-selection byte at RSP+0x88 to zero at PC 0x43f;
PC 0x4a6 tests that byte before the PC 0x4ae branch to the sleeping call.
sleep-copy-arguments.txt keeps the loop and argument instructions. The sleeping
call instruction alone does not establish a reachable sleeping call in P.
B must retain that flag and the exact helper-output addresses. P also directly
reads the legacy bpf_get_current_task scalar result at PC 0xa51, after adding 0xd50.

skb-programs.json records both entry instructions under the existing physical
sk_buff ABI. P reads 4 bytes at offset 88 and 8 bytes at offset 168. The physical
sk pointer is at offset 24; physical offset 168 contains a 4-byte union.
These frozen P accesses remain recorded refusals.

context-programs.tsv records the 45-request Tetragon context inventory against
the retained vfscalar21 receipt. All 14 generic_kprobe_actions requests are
accepted after e38ac0620c's scalar-push/context representation change. The
17 filter_arg requests retain their frame refusals and the existing frame owner.
The 14 process_event requests retain their native task and sleeping-helper sites.

The queued window.sh recovers exact 64-bit context-pointer round trips with
constant displacements for tracing-context loads. Its new BCC B and application
checks precede its production commit. Variable displacements keep their original
representation. The following all-program check runs outside the writer window.
Raw records: /workspaces/kprog-raw/verify-fix-ctx1-20261202/.

The continuation trace records the helper output at entry-relative [-88,-80)
and the selection byte at -176. Both the sleeping copy and probe-read calls
use an 8-byte output; the output does not overlap the selection byte.
sleep-current-correspondence.json records the linked native instruction PCs,
operand aliases, object hashes and all 14 retained process-event verdicts at
e38ac0620c. Those B stop first at a stack write at -696. The current read-set
render retains 57 auxiliary cells, including selection-byte cell 39. The
separate frame repair precedes a new-B load that can reach this helper path.
This trace consumes retained verdicts and performs no verifier load.
