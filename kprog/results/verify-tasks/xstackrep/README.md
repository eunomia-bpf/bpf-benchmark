# post-fBBMk9 stack representation checkpoint

Inspection worktree base: `7781c68d5869b526b48467520eb0ab2d18a4bc53`. Production changes: 0 lines.

| Application | Named requests | Retained accepted before | Accepted after inspection | New loads |
|---|---:|---:|---:|---:|
| Tracee | 1 | 0 | 0 | 0 |

The retained stock-verifier result is refused: `R2 invalid mem access 'scalar'`
at B instruction 363070, after 33,635 processed instructions (stack depth 496).
This session inspects retained artifacts and renders source from the retained
P object; it performs zero B compilations and zero verifier loads.
Full application counts remain the coordinator census's responsibility.

The native store at PC 0x1df saves RBX at RSP+32. PC 0x50ae reloads the 64-bit
value from that slot; PC 0x50b3 dereferences it at displacement 24.
The retained B reload is instruction 363025, mapped by DWARF to generated
source line 18548. Its address is a map value with key size 4 and value size
280, the simulated stack's size. The reload yields a scalar; the later
32-bit dereference at B363070 is declined by the stock checker.

The rendered source includes typed cell 4 and all 35 cells of the 280-byte
stack. The missing pointer alternative is localized to the saved typed cell's
save/erase/read path. Its exact transition remains open. The separate P-side
direct read at native PC 0x2c8 remains recorded by xscalar's
`native-evidence.json.gz` and the raw instruction-contract record.

The retained B generation commit is dad080996b7148a44528342d3641919077621766.
Its load used verify tool tree 7af777daa2130dff6b77289e410a0e3e1cdbb473;
verify_guest.py SHA-256 is
8c78220f6301f928e987fa7fde24854c12131b6a581461e3222a03eb0d65cd56.
`diagnosis.json` records exact artifact hashes, source correspondence and
persistent raw evidence paths.

## Exact next step

Create a fresh xstackrep task worktree. Start from
`/workspaces/kprog-raw/xstackrep/render-inspect.py`, `requests.tsv`, and
`source-locations.json`. In `kprog/x86/x86_sim_local_bpf.h`, trace typed cell 4
through the PC 0x1df store and PC 0x50ae reload using STACK_VALUES_SAVE,
STACK_VALUES_ERASE, STACK_VALUES_CALL_FRAME, and EXEC_MOV_LOAD. Determine
which operation removes or suppresses its saved pointer/tag. Preserve P's
bytes and memory operations. After a faithful B-side change, generate one new
B with that worktree's `kprog/verify/gen.py` and load it once, recording any
subsequent P-side refusal. The retained B is kept without another load.

Checkpoint ends after the localized diagnosis; the B-side fix remains open.
