# post-fBBMk9 saved-cell invalidation checkpoint

Inspection base: 1b3787a2fe23a540fca87c61023eb2886fe7952f.
Production changes: 0 lines. B compilations: 0. New verifier loads: 0.

| Application | Named requests | Retained accepted before | Accepted after inspection | New loads |
|---|---:|---:|---:|---:|
| Tracee | 1 | 0 | 0 | 0 |

The retained refusal remains B363070, R2 invalid mem access 'scalar',
after 33,635 processed instructions. Its B generation commit is
dad080996b7148a44528342d3641919077621766; its load used verification-tool
commit 7af777daa2130dff6b77289e410a0e3e1cdbb473. This inspection used
verification tree 321c65c8652e7ca75357c242defa7d0ee033c228 and performed
no loads. Full application counts remain the coordinator census.

The retained P object was rendered using this worktree's generator.
P0x1df, P0x50ae and P0x50b3 retain the predecessor's exact generated
source lines, 2314, 18547 and 18550. The six inspected save/read/frame/
erase/write-helper/tagged-store macros match the retained generation
commit. The persistent macro comparison includes their hashes.

DWARF mapping associates 21,870 retained log instruction entries with
1,494 P location transitions and 803 distinct P locations. The two
helpers whose wrappers clear all saved facts are at P0x30a8 and P0x531e;
neither location appears in those mapped entries. The mapped writable
helper is P0xa0a: its destination is copied from RBP at P0xa02 and its
length is 16 at P0xa05. P0x9fe formed RBP from R13+0x3c.
The mapped records include several distinct definitions of R13, including
reloads from RSP+32 and an ordinary-memory load at P0x5e7.
These are source-location records across verifier exploration, not a
single reconstructed native execution.

The exact cell-4 invalidation remains unresolved. A writable helper clears
all saved facts when its destination has scalar provenance. Tagged stores
also clear all facts for scalar-address destinations. Their actual tag
dataflow is the next required evidence. The existing P-side direct read
at P0x2c8 remains in xscalar's receipt. No change is proposed from an
unproved alias assumption.

## Exact next step

Create a fresh task worktree. Start from
/workspaces/kprog-raw/xstackrep/xstackrep2/path-summary.py,
/workspaces/kprog-raw/xstackrep/xstackrep2/trace-cell.py,
native-path.json and retained-executed-locations.json in that directory.
In kprog/x86/x86_sim_local_bpf.h, establish the first executed
STACK_VALUES_CLEAR or overlapping ERASE between the P0x1df save and
P0x50ae reload. Resolve the destination tag at P0xa0a and scalar-address
stores on the corresponding verifier branch, rather than treating the
combined location list as one path. Preserve P's bytes and memory
operations. A faithful B-side fix then needs a newly generated per-program
stock-verifier load; record any P-side refusal that becomes first.
The broader set of typed-cell/scalar reloads remains to be identified.

Raw evidence and inspection scripts remain under
/workspaces/kprog-raw/xstackrep/xstackrep2/. The original xstackrep records
are retained. diagnosis.json names source and tool identities and hashes.
