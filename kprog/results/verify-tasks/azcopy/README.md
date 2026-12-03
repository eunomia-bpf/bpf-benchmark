# arm64 Tetragon bounded-copy diagnosis

Diagnosis snapshot: 7db40aa09191ea9451a867b28f3d026c77b5b553.
Retained verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Production changes: 0. New B generations: 0. New stock-verifier loads: 0.

| Application scope | Before accepted | After retained accepted |
| --- | ---: | ---: |
| Tetragon post-Z9ztjU | 0/1 | 0/1 |
| Tetragon post-EeZd6b control | 1/1 | 1/1 |
| Tetragon combined task scope | 1/2 | 1/2 |
| Tetragon whole application | census-owned | census-owned |

vlog-summary.tsv preserves fresh summaries of the retained loads.
post-Z9ztjU refused at B3939 after 16777217 processed instructions, stack
400. post-EeZd6b retains acceptance after 3538959, stack 16.
per-request.tsv names the retained logs and hashes both native P and B.
No new verdict is claimed. No worktree or guest was started.

## Copy bounds and the actual outer loop

The linked native P offsets below come from its retained proof object.
The original request.native.o remains unchanged; its hash is recorded.
P0x31c initializes W23=0. P0x5e8 increments W23, P0x5ec compares it with
2048, and P0x5f0 branches to P0x354. Thus 2048 bounds the enclosing traversal,
not a unit-stride byte-copy loop. The retained refusal tail has outer count
2046 at fp-376. B3939 reloads a simulator value after the last-byte store;
the checker reports its analysis limit there, without a memory refusal.

Within one traversal, P0x550 sets W8=W9&255. P0x560-0x564 gate the 8-byte
copy by that value. P0x5a8 initializes the remainder index to W9&248.
P0x5b0/P0x5b4 copy 8 bytes at a time. P0x5f8/P0x5fc optionally copy 4,
P0x608/P0x60c optionally copy 2, and P0x618/P0x61c optionally copy 1.
The low three bits of W9 select the remainders. The largest byte index
is 254, reached for a 255-byte copy. Each read width is part of native
fault behavior; replacing this with independent byte reads would change
which bytes a fault zeros and which observations occur.

P0x524 subtracts the selected length from the destination offset. P0x52c
exits on underflow; P0x530/P0x534 limit the result X12 to 4095. P0x540
can write one separator byte at that offset, and P0x554 selects destination
X0 at X10+X12 or X10+X12+1. The greatest relative byte written by the
following bounded copy is therefore 4095+1+254=4350. The retained
buffer_heap_map value size is 4352 (map-shape.json). This establishes this
local destination extent; it is not a whole-program acceptance result.
No P-side defect is established by this slice.

## Generator boundary and next candidate

The current generate_micro_sim_proofs.py matcher at lines 1513 onward
recognizes a different sequence: mov/sub/cmp/b.eq/add/ldrb/tst/strb/mov/b.ne.
It specializes a zero-based string-copy loop with early exit on a zero byte.
This native sequence instead has an 8-byte loop followed by 4/2/1-byte
remainders and no zero-byte terminator. It reaches the generic instruction
lowering. The existing ARM64_SIM_L_COPY_SCALAR8_INTO helper cannot be reused
as-is with the same semantics. matcher-slice.txt preserves the exact source.

The retained B3548 has the full W9 representative with upper bound
0xfffffffe; B3549-3556 project and branch on its remainder bits. P's bulk
length is separately W8<=255. B3877-3934 expands source tag dispatch,
address arithmetic and native-fault alternatives for just the final
P0x618 byte read. The refusing path has source tag R7=0, scalar R5<0,
index R6=4, takes the address-below-4096 branch, then B3938 stores zero.
This is a concrete B representation/complexity investigation target.
The marginal instruction cost of those representations is unmeasured.

Exact next step: create wt.sh new azcopy for a production candidate at
current master. Start with kprog/arm64/micro-prog/generate_micro_sim_proofs.py
and kprog/arm64/arm64_sim_local_bpf.h, using post-Z9ztjU-p-copy.txt and
post-Z9ztjU-b-copy.txt. Represent the bounded 8/4/2/1 copy with its native
range information and preserve each native-width read/fault and all register
and flag effects. Choose the implementation after inspecting the current
source. Do not substitute the existing zero-terminated scalar8 helper.
Generate fresh B for post-Z9ztjU and post-EeZd6b from that worktree, load each
once with the stock checker, and land only with gain and no accepted loss.
Keep the current checker's refusal until a fresh changed B is accepted.

Inputs: requests.tsv copies the two rows from aloopexit4/requests.tsv.
Raw evidence and the extraction script: /workspaces/kprog-raw/azcopy/.
The task's acceptance/P-side completion condition remains open; this session
ends after the bounded-copy diagnosis for the coordinator's next session.
