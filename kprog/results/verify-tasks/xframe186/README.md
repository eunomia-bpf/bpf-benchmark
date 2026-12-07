# xframe186: native stack LEA known bits

The completed predecessor candidate 9ad9266375 is refused at B37671,
P0x154e, after 63,430 processed instructions, with a 472 B frame and a
480 B rounded chain. The earlier c03109b5e3 verdict remains refused at
B32906, P0x166e, after 63,397 processed instructions. Each verdict remains
attached to its own B. The predecessor generated successfully, compared
different with bsame, reserved its index claim, loaded once and added the
refusal successfully. Its verification source commit is
42fcceacadeccb063f960d8a1beeaca6b036c403.

The measured cause is stack-address interval loss at native LEA RSI,[RSP+4].
Native analysis proves incoming SP origins -184 and -168. The bytecode adds
an unrestricted signed scalar to private stack map base+408 at B37671.
The candidate preserves the fixed SP bits and retains its runtime varying
bits before forming exactly the same stack address and tag. It adds no
branch and preserves native flags. The design sentence is:
受保护的 service 把忠实解释器 I 特化到 P.

Production candidate b7833fd6c2 and its four restored dependencies remain
in the task worktree until the first candidate verdict. The five focused
cases include compiled native-value comparisons across multiple contexts;
six copy-count tests, nine private-store cases and 12 fixed-stack tests pass.
Generation is running with a 6 GiB process limit; guest loading runs outside
that limit. The driver compares with the completed predecessor B and stops
on an unchanged B, a retained verdict or a busy claim. Every changed B gets
at most one new stock-checker load. See result.md for exact continuation,
PIDs, expected finish, paths and TTL. All logs remain under the raw path.

| Application | Named before | Named after | Application before | Application after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/33 | 0/33 | 68/116 | 68/116 |
| Tracee | 0/19 | 0/19 | 132/165 | 132/165 |

These are the supplied snapshot counts. No census was run and the new
candidate has no completed verdict yet.
