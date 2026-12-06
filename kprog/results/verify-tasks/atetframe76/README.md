# Tetragon configured target and address-range transport

This step records the target image, its allocator configuration evidence and
where the current lowering loses the request's map-value interval. It makes
zero new production edits and produces no new B. The configured allocator
argument fixes the high byte under its premises; the generator has no target
configuration binding and does not transport that argument to the measured
instructions.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | retained frame group from atetframe69 | 0/16 | 0/16 |

These scopes overlap. Other applications and the fourteen queued requests
have zero generation and loads. Application totals stay with the census.
B at `5d8324c98e049a00ae456673f9b3b2c090f46cec` retains its refusal at
B33804 after 702,715 processed instructions, frame 504 B. The verification
source is `c65d03ba6587a59916d4e33853e8757c12664b10`. One read-only index
lookup returns its one matching load. Generation, bsame, claims and loads
are zero in this session.

The Spark relay request `atetframe76-001` completed with exit 0. Spark1's
`/home/yunwei37/kprog-arm64/Image` has SHA256
`0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`.
This equals the local boot Image and the image identity recorded by the
retained atetframe65-001 load. Neither image embeds IKCONFIG. The local
`.config` has digest
`29ec41dbd9a2c91e46dfd8b2fd5ad649fa0710fcafa80c67593ed406ba64e680`:
48-bit VA, 4K pages, SMP and NUMA, both initial per-CPU allocation methods,
and KASAN disabled. Capability symbols such as HAVE_ARCH_KASAN_SW_TAGS do
not enable KASAN or its tagging modes.

Twelve relevant allocation functions match byte for byte between that
Image and local vmlinux: pcpu_create_chunk, pcpu_get_vm_areas,
pcpu_embed_first_chunk, pcpu_page_first_chunk, pcpu_fc_alloc,
setup_per_cpu_areas, percpu_array_map_lookup_elem, pcpu_alloc_noprof,
memblock_alloc_try_nid, memblock_alloc_range_nid,
__vmalloc_node_range_noprof and vm_area_register_early. Each byte range and
hash is retained. Whole-image equality to the current vmlinux is not
asserted: the recorded comparison finds differences in .text, .rodata,
.notes, .BTF_ids and .init.text. The two differing .text bytes belong to
btf_parse_vmlinux; the two differing .init.text bytes belong to
btf_vmlinux_init. The image and every earlier verdict keep their identities.

The configured path starts at `drivers/base/arch_numa.c:157-188`, including
the page-backed fallback. The embedded allocation obtains ordinary linear
mapping storage from memblock; its 48-bit lower bound is PAGE_OFFSET =
0xffff000000000000. The page-backed initial allocation uses
vm_area_register_early, whose `vmalloc.c:3185` bound keeps its entire area
within VMALLOC_END. Dynamic allocations use pcpu_get_vm_areas, whose
`vmalloc.c:4887-4888` bounds select VMALLOC_START..VMALLOC_END. Under this
configuration both are below VMEMMAP_END = 0xffffffffc0000000. The disabled
KASAN vmalloc hook is empty; the disabled arm64 tag-shift operation is zero.
The earlier software-tag path therefore supplies no tag for this configured
allocator. CPU coordinate cancellation returns the allocated unit word,
with its object offset, as established by the recorded source ranges.

Six Lean lemmas pass in ConfiguredRange.lean. Under the allocator-region
premise, a returned word in
[0xffff000000000000, 0xffffffffc0000000] plus any displacement through 6299
has top byte 255, bit 63 set, and no unsigned wrap. The coordinate theorem
carries the region bound through the per-CPU inverse conversion. The ADDS
lemma covers the last addition by eight: N=1, Z=0, C=0, V=0, PL=false;
TBZ63 is untaken. The cell theorem transports an unchanged full word through
a spill and reload. These arithmetic and cell lemmas do not establish the
actual program's unchanged-cell or target-binding premises by themselves.
The proof checker exits 0 with an empty log.

The invocation-level gap is concrete. trusted_specializer.py supplies only
native_symbol, value_offset, map_type and value_size in map bindings. The
retained index context has no architecture, kernel image or configuration
field. A target configuration fact is therefore absent from that request's
input relation. BTF supplies layout rather than an allocator return word.
configured-target-contract.json records the missing explicit connection for
process_call_heap (type 6, value size 25,632).

The restored pass was inspected on the retained P without generation.
map_value_intervals sees a nonnull process_call_heap origin at P0x3c. At
P0x14c it retains only x8's scalar interval [0,2047]; its states at P0x150,
P0x2fdc and P0x2fe4 are empty. This pass clears facts at internal calls and
seeds internal function entries without caller facts. It also lacks
spill-cell transport. Supplying a target range alone would leave the
measured predicates without a usable source-origin fact. This is a
compiler input-contract and transport cause; it makes no new semantic
refusal judgment on P.

P-origin.txt and P-forwarding.txt retain the defining lookup, forwarding
call and P0x2fdc/P0x2fe0/P0x2fe4 instructions. B-spill-predicates.txt retains
the corresponding reload and predicates, including B33804. Existing P/B
hashes, target hashes, indexed verdict and inspected source identities are
recorded alongside this receipt. No PL or TBZ replacement is made.

Next: consume an explicit target image/configuration premise in the arm64
map-value binding, using the recorded configured allocator range; carry
that identity and relative interval through internal call arguments,
returns and unchanged spill cells, with conservative joins and helper write
invalidation. Confirm that the actual states at P0x2fdc and P0x2fe4 contain
the process_call_heap fact before lowering either predicate. Generate
post-JJoagQ from that committed task source, compare with retained B using
bsame, claim/load a different B once and land on a named-request gain.
Continue to the other fourteen requests after that gain. No background jobs
remain. Raw evidence is /workspaces/kprog-raw/atetframe76/.

Restored candidate c6c3d4efa8 (original 7d1ffa7e5d), 827 additions and 14
deletions restored with zero new production edits, is unlanded and saved at
/workspaces/kprog-raw/worktrees-saved/kprog-atetframe76-20261206T021412Z. The task worktree is removed.
