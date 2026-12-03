# x86 Katran: retained-object analysis

Offline analysis of the reported x86 Katran result on image
`d295375384910f503169365c437ed045f2bd2dd7503d681090b233ff304b4c30`.
The concrete historical link difference is the treatment of lookups through the
selected LRU map: May's linker could assign a `stats` array lookup to such a
call; the reported image's linker dispatches on the actual map. The retained
material locates that difference and the compiler changes below. Its coverage
stops short of assigning nanoseconds to each change.

## Run and program identity

The [reported ledger](../../run-ledger-20261201/x86-reference.md) names image
`d29537538491`, source `28feb1363`, and stats-on run
`x86_kvm_corpus_20261129_152222_296206`. The rotate's retained
`/workspaces/kprog-raw/coordinator/x86-rotate-20261129-d295/chain.done` names
that full image ID. The comparison run is
`x86_kvm_corpus_20260529_061439_040837`.

| Recorded run | eBPF ns/call | Native ns/call | eBPF/native | Active programs eBPF/native | Installed bytes eBPF/native |
|---|---:|---:|---:|---|---|
| May `20260529_061439_040837` | 178.3 | 142.4 | 1.252x | 1/1 | 13,629 / 10,192 |
| d295 `20261129_152222_296206` | 196.9 | 163.9 | 1.202x | 1/1 | 13,641 / 10,117 |

These are the existing per-call numbers. Each arm's one active program is
`balancer_ingres`. The manifest resolves that truncated kernel name to
`balancer.native.o`, symbol `balancer_ingress`; its other entries are
`healthcheck_enc` and `xdp_root`. `healthchecking.native.o` is outside this
manifest. The d295 native-phase shim log lines 58–60 records original tag
`90e1a12c30a4bce5`, native tag `59f4a931744dcdc6`, and one replacement.
The eBPF translated size is 23,840 bytes in both recorded runs.

The raw counters are in each run's `details/apps/katran.json`:
May eBPF 239,674,138,213 ns / 1,344,122,378 calls and native
210,779,114,317 / 1,480,221,104; d295 eBPF 237,928,214,140 /
1,208,564,131 and native 223,125,796,710 / 1,361,761,685.
The retained worker configurations match between phases in each run.

## P and its compile inputs

Compared the retained May stage at
`/workspaces/kprog-raw/paper-tree-untracked/vendor/build/native-bpf/x86/stage/katran`
with `vendor/build/native-bpf/x86/stage/katran`. The current balancer's whole-file
SHA-256 is `2cd161cd41335b50a7abda503a5bddf8ddd5064625e7dafbe5e2de330e6f4ae5`.
It equals the value in
[image-receipt.json](../../x86-verify-20261201/head-image/image-receipt.json).
[image-vs-head.json](../../x86-verify-20261201/head-image/image-vs-head.json)
records executable-section equality to d295 for all 112 staged native objects.
This is the retained provenance chain for comparing P; installed code also
contains link-time expansions and relocations.

| Static property of `balancer.native.o` | May stage | Current stage matching d295 P |
|---|---:|---:|
| `balancer_ingress` / `xdp` bytes | 7,965 | 8,021 |
| `.text` bytes, containing `jhash` and `jhash_2words` | 319 | 319 |
| Instructions in `balancer_ingress` | 1,818 | 1,796 |
| Call instructions | 87 | 87 |
| Conditional moves | 12 | 0 |
| Conditional jumps | 222 | 246 |
| `bpf_map_lookup_elem` named call relocations | 0 | 66 |
| Integer divide / multiply instructions | 0 / 2 | 0 / 2 |

The `.text` section is byte-identical, SHA-256
`eb44445532f409e96c54adcddbc6767c230e5475bb58116e86384ba7f1524e21`.
`git diff --stat 82ec89cb4 28feb1363 -- vendor/bpf/katran` is empty.
The relevant changed compile inputs are outside the app source:
`253ab4f834` force-includes `katran-helpers.h` and calls helpers by name;
`3e6b8b0a7c` adds `-mllvm -x86-cmov-converter-force-all` to the common x86
architecture flags. Both appear in `28feb1363:vendor/bpf/Makefile`.
The old object's 12 cmovs comprise six `cmovb` and six `cmove` instructions.
The new object has 84 named helper-call relocations, plus three calls into
`.text`. Static instruction counts cover all branches of the function.

Both objects already implement `% 65537` with the same multiply/shift
sequence: `mov $0xffff0001,%edx; imul %rcx,%rdx; shr $0x30,%rdx`, followed
by shifts/or/subtraction. The multiply sites are May `0x122b` / `0x19e1`
and current `0x129e` / `0x1900`, relative to `xdp`.

## The LRU link difference

In `balancer.c:838–850`, the selected map is the lookup result from
`lru_mapping`, or `fallback_cache`. Subsequent connection lookups use that
map with the packet flow key. The d295 shim log records `katran_lru0` and
`fallback_cache` as type 9, key 40 bytes, value 16 bytes, with 1024 and
1000 entries respectively. `stats` is type 6, key 4 bytes, 1024 entries.

The existing [offline replay](../../katran-callorder-20261123/replay.out)
and its [recipe](../../katran-callorder-20261123/replay.sh) identify native
lookup calls 38, 43 and 44, proof-object offsets `0x14b8`, `0x166f`,
`0x16c7`, receiving `stats` lookup sites 32, 37 and 40. Those offsets belong
to the replay's 8430daa81 proof object. The retained May stage also has
stack-map lookup instructions at `xdp+0x14bf`, `0x1676`,
`0x16ce`, using map `0x78(%rsp)` and flow key `0x40(%rsp)`.

The replay uses the saved 11-16 plan
`kprog/results/shared-hash-regression-20261116/katran-shared.link-plan.json`.
Its sites 32/37/40 all have `kind=percpu_array`, `map_name=stats`,
`max_entries=1024`. Applied to the flow key's first IPv4 word for source
10.0.0.2 (`0x0200000a` on x86), that form returns NULL before a hash lookup.
The actual LRU helper hashes and searches the flow key.

Direct source comparison confirms `select_lookup_site` is byte-identical
between May `82ec89cb4:native-sim/x86/native_lab/native_link/src/x86.rs` and
`8430daa81:kprog/x86/native_lab/native_link/src/x86.rs` (function SHA-256
`949238bcb8696a9a8b889ae13454a721d049168fceddeb1e7f125980c3dc7626`).
Its unknown-map case consumes the first unused lookup site.
`a04e31ae9` replaces that case with the generic helper. The corresponding
function in `28feb1363` retains generic dispatch for unknown maps and adds
full map-identity matching before truncated names. This establishes the
historical binding difference independently of timing.

## Remaining optimization and evidence boundary

A concrete LTO candidate is carrying the possible LRU map types through the
`lru_mapping`/`fallback_cache` merge to bind the real LRU lookup helper
directly. Such binding must preserve key hashing, lookup, reference marking
and updates for every possible selected map. This follows the design's
link-time binding and inlining of maps/helpers. Its time saving remains
unmeasured. The `% 65537` multiply reduction is already present.

The earlier [Katran profile record](../../katran-callorder-20261123/README.md)
locates samples at the loads after `ch_rings` and `server_id_map` lookups on
image dcf4a1aef. Its raw profile remains in
`/workspaces/kprog-raw/coordinator/profile-20261123/katran-dcf4a1aef`.
That profile belongs to the named earlier image.

The two timed-run directories retain counters and worker output; d295 also
retains shim logs. They contain no final native blob, applied link plan,
patched relocation table, instruction-level execution counts, LRU content/hit
history, or d295 instruction profile. The saved 11-16 replay plan is a
historical input, rather than the applied plan of either timed run. These
missing artifacts leave the exact 1.252x-to-1.202x contribution of LRU
binding, branch lowering, and runtime map state unresolved. The receipt
retains both recorded numbers.

Analysis outputs and recipe are on the PVC at
`/workspaces/kprog-raw/pxkatran/{analyze.py,analysis.json,analysis.log,may.dis,current.dis,lookup-binding.txt}`.
The recipe uses ELF section/symbol/relocation reads, `objdump -dr`, and JSON
counter reads; analysis HEAD was `ba2096a7065a2a4e025c7e49d93601ebec0375fe`.
This task changes this receipt only. Katran remains one active measured
program per arm; verification census counts are unchanged because this task
performs static analysis only. No timing, image build, or verifier load ran.
