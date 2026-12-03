# arm64 Tetragon mutable-map scalar observation

Worktree source: 1edfc34dc44cc98f8c9252303cda2e09ee899a74.
Kernel source inspected: 7647a62dea39f0515785a55c1afd64ba8b1456bf.
Retained load verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Production changes: 0 lines. New B generations: 0. New stock-verifier loads: 0.

| Application scope | Before accepted | After retained accepted |
| --- | ---: | ---: |
| Tetragon 14 targets | 0/14 | 0/14 |
| Tetragon targets plus post-EeZd6b | 1/15 | 1/15 |
| Tetragon whole application | census-owned | census-owned |

baseline-vlog.tsv and candidate-vlog.tsv were freshly produced with
coordinator/tools/vlog.py. The 14 baseline logs retain B10693,
processed=16777217. post-EeZd6b retains acceptance, processed=3538959.
The two retained narrow-stack candidate loads, post-5sOQk2 and
post-BvRFVA, retain B6501, processed=7153: math between map_value
pointer and 4294967168 is not allowed. The other 12 candidate loads
remain unperformed. per-request.tsv records those distinctions.

## Completed semantic diagnosis

The aloopexit10 CFG proves that P0x3e0 is the sole intraprocedural
reaching store for P0x4ec. That establishes same-invocation stores,
not exclusive ownership of the external map value.

map-shapes.json records process_call_heap as PERCPU_ARRAY, key size 4,
value size 25632, one entry, flags 0. The field is at value offset
25616. The loader creates this map with those flags and only freezes
type-2 maps bearing the readonly-program flag. process_call_heap stays
writable and unfrozen. The loader source matches the retained tool
commit byte for byte; map-observation-evidence.txt records that check.

The kernel's bpf_percpu_array_update takes the per-CPU value pointers
and copies userspace values to them. The syscall dispatch selects this
function for PERCPU_ARRAY. The syscall performs the update before its
maybe_wait_bpf_programs call. Per-CPU storage therefore does not give
this field an exclusive same-invocation write history under the map's
ordinary update semantics. This is source-grounded semantic reasoning;
no concurrent update or native execution was performed in this step.

Preserving actual map stores while serving the later load from a
private scalar would erase a possible memory observation. Tracking
direct aliases and helper destination writes alone does not justify
that transformation. P is already native instruction bytes; a C
source-level assumption about data races cannot replace its actual
load instruction in a faithful translation.

P-slices.txt records P0x4ec LDR, P0x4f0 SUB, P0x4fc B.GT, P0x9f8
SUBS, P0xa04 CSEL and P0xaf8 ADDS. scalar-arithmetic.txt evaluates
the retained reload-9 path using native 32-bit and zero-extension
semantics. The result is X19=4294967168, matching B6501. This identifies
a native arithmetic/checker-policy obstruction when that map observation
is allowed. It establishes no observed native memory-safety failure.
The B10693 complexity verdicts for the 14 baselines remain separate
retained results.

input-identity.tsv freshly hashes all 15 request inputs. The 14 targets
share both native and metadata digests, so this memory observation
analysis applies to each named target. Their individual retained
verdicts remain as reported in per-request.tsv.

## Exact next step and blocker

Resolve the memory-ownership contract for process_call_heap before
implementing external-map scalar forwarding. Start with
map-observation-evidence.txt, map-shapes.json, P-slices.txt and the
aloopexit10 native-flow.txt. The current ordinary writable-map contract
does not supply the required exclusion of external writes. An application
convention alone is not a property of the frozen native program or the
standard checker.

The inherited private-stack candidate remains
/workspaces/kprog-raw/aloopexit8/candidate.patch. If the coordinator
continues that independent range-preservation change, generate its new B
for all 14 targets plus post-EeZd6b in a task worktree and retain every
individual stock-verifier verdict; the two earlier loads already expose
the map arithmetic obstruction. No external-map forwarding candidate was
made here. The stock checker, map permissions, P and timing paths were
unchanged. post-Z9ztjU remains a separate byte-copy-loop task.

Raw evidence and this receipt: /workspaces/kprog-raw/aloopexit11/.
This diagnosis ends the session. The empty task worktree is dropped.
