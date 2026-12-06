# Tetragon map-value high-bit input contract

The current arm64 pointer representation leaves the numeric origin of the `process_call_heap` result as an explicit invocation binding. Its `ValueRep` relation permits either value of bit 63. Three theorems in `AddressContract.lean`, checked against the existing formal modules, establish arbitrary-origin representation, two opposite-bit witnesses for the same typed pointer offset, and the unchanged materialization of map-value tag 6. This completes this step's input-contract-cause outcome. Production sources and the admission contract retain their current contents.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | earlier frame group, retained from atetframe69 | 0/16 | 0/16 |

Other applications have zero generation and loads. The coordinator census owns application totals. The retained B at `5d8324c98e049a00ae456673f9b3b2c090f46cec` remains refused at B33804 after 702,715 processed instructions, with a 504-byte frame. Its verification source is `c65d03ba6587a59916d4e33853e8757c12664b10`. One read-only index lookup finds its single completed load. This step performs zero generation, bsame comparisons, claims and loads because it produces no changed B.

## Instruction and spill evidence

The retained P and B hashes match atetframe71's evidence. P0x30 obtains H from `process_call_heap`; P0x3c retains it in x20. P0x144–150 and the two call sites form H+144+d+delta, with d in [0,2047] and delta in {0,4}. P0x2fd0–2fd4 retains length<=4096. P0x2fdc therefore computes `(H+152+d+delta+length) mod 2^64`, with relative interval [152,6299]. The map value is 25,632 bytes. The recorded halfword access has maximum exclusive relative end 6301.

P0x2fe0 PL and P0x2fe4 TBZ both test bit63(x2)==0. Along the PL fallthrough N=1, TBZ is untaken. B33792 reloads the pointer-bearing slot at r10-0x148; B33793 and B33800–33802 form the address. The retained state at B33802 identifies `process_call_heap`, fixed offset 152 and variable interval [0,6143] on the delta=0 path. B33803 copies that pointer and B33804 applies the first operation at the recorded refusal. The spills preserve the pointer identity; they supply no extra physical-origin premise. `P-origin.txt` and `B-spill-predicates.txt` retain these instruction excerpts.

## Target and representation contracts

`design.md:134–137` requires a faithful interpreter specialized to P, and semantics-preserving LTO subsequently binds maps, helpers and relocations. `Arm64Registers.lean:5–9` explicitly separates binding physical pointer origins and relating native ranges/permissions into additional obligations. Its `ValueRep` at lines 24–28 relates a typed pointer to `base+offset` for an arbitrary supplied base. `Reference/Provenance.lean:25–30` and `ARM64_SIM_L_MATERIALIZE_INTO` add numeric origins for STACK and RETURN; MAP_VALUE retains its supplied full word. The pointer writer theorem retains this same explicit address relation.

The native kernel source identifies the concrete allocation route: `arraymap.c` allocates each per-CPU array value with `bpf_map_alloc_percpu`, and lookup returns `this_cpu_ptr(array->pptrs[index])`; `syscall.c` delegates allocation to `__alloc_percpu_gfp`. The arm64 layout documents TTBR1 kernel mappings. Its selection bit is 55. The address headers separately define top-byte replacement and tag removal; TTBR1 membership alone therefore supplies no bit-63 theorem for a tagged representation. The KASAN tag constants describe configuration-dependent tag ranges. They do not establish which tags this per-CPU allocation returns.

The generator supplies native symbol, map type, value size and optional value offset as trusted map bindings. These fields establish map identity and shape, rather than a numeric H interval or a tag invariant. The formal `PointerOrigins` relation accepts both witness origins used here. Python checks every one of the 6,148 offsets for each origin (12,296 checks); four additional generic representation witnesses keep bit55=1 while varying bit63. All these words are representation/arithmetic witnesses, rather than observed allocations or claims about the allocator's returned tags.

The measured cause is the missing connection from this invocation's per-CPU helper result to a target range and tag invariant in the current P representation contract. This is a representation proof gap; this step makes no new semantic refusal judgment on P. The bounds and branch correlation remain available.

## Exact next step

Discharge the physical-origin obligation for this specific map-type-6 helper result: connect its actual allocator/lookup path to the native invocation's `PointerOrigins` entry, establish its returned top-byte/tag behavior and nonwrapping object range, and prove bit63(H+offset) for every offset in [152,6299]. Carry that established property across the recorded copies and spill slots. Use it to lower both PL and TBZ, generate post-JJoagQ, compare against the retained B with bsame.py, and claim/load a different B once. Land a named-request gain before continuing to the other fourteen. There are no background jobs.

`address-contract.json` records source hashes, the kernel source commit, instruction identities, witnesses and operation counts. `contract-excerpts.txt` stores bounded source evidence. Raw output is `/workspaces/kprog-raw/atetframe73/`. The task worktree contains zero production changes and is removed after the evidence is preserved.
