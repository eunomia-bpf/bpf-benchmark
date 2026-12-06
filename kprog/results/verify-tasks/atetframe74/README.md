# Tetragon map-value target-range contract

This step records the input-contract cause for post-JJoagQ with the concrete
allocator and tagging instructions. The generator's present binding identifies
the map and its value extent; it leaves the returned numeric top byte open.
The saved production candidate is restored as `7d1ffa7e5d` for analysis and
remains unlanded. This step adds zero new production changes.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | retained frame group from atetframe69 | 0/16 | 0/16 |

Other applications have zero generation and loads. Application totals remain
with the coordinator census. B at `5d8324c98e049a00ae456673f9b3b2c090f46cec`
retains its refusal at B33804 after 702,715 processed instructions, frame 504 B.
Its verification source is `c65d03ba6587a59916d4e33853e8757c12664b10`.
A read-only index lookup returns its one completed load. Generation, bsame
comparisons, claims and new loads are all zero: the analysis produces no new B.

## Target path and its configuration premise

The map-type-6 lookup returns `this_cpu_ptr(array->pptrs[index])`
(`arraymap.c:253–262`). Its allocation calls `__alloc_percpu_gfp`
(`syscall.c:577–588`). Dynamic chunks obtain their base from `vms[0]->addr`
(`percpu-vm.c:342–350`), and `pcpu_get_vm_areas` calls
`kasan_unpoison_vmap_areas` before returning (`vmalloc.c:5035–5044`).

This is the additional concrete connection beyond atetframe73's tag constants:
`kasan/common.c:599` writes the return of `__kasan_unpoison_vmalloc` back into
`vms[0]->addr`. The software implementation calls
`set_tag(start, kasan_random_tag())` at `kasan/shadow.c:634–638` for this
non-executable mapping. `kasan/sw_tags.c:65–72` produces the tag modulo 254.
The permitted tag domain therefore includes bytes with either value of bit 7.
The arm64 `__tag_set` operation replaces the upper byte (`memory.h:296–310`).
These are source-configuration facts, not observed native allocations or a
claim that the retained guest enables software tags.

The per-CPU coordinate transform does not establish a different high bit.
`percpu.c:115–118` subtracts the boot base and adds `__per_cpu_start`;
`this_cpu_ptr` applies the CPU offset in `percpu-defs.h:234–256`. The generic
setup's offset is the inverse base displacement plus the unit offset
(`percpu.c:3319–3321`). Their modular cancellation retains the chunk word,
including its tag. `percpu_coordinates` proves that arithmetic identity.

The local build configuration at
`/workspaces/.agent-state/kprog-ck/build-arm64/.config` reports 48-bit VA,
SMP enabled and KASAN disabled. Its digest and selected lines are recorded.
This local configuration is not an authenticated binding to the P invocation
or the retained Spark image. `gen.py` supplies the target BTF and architecture;
the map binding in `trusted_specializer.py:76` has `native_symbol`,
`value_offset`, `map_type` and `value_size`. The recorded request context has
no configuration or returned-tag/range premise. BTF supplies type layout,
rather than an invocation's allocation address. The existing `PointerOrigins`
and `ValueRep` leave the numeric base explicit.

## Instruction and proof outcome

P0x30 obtains H, P0x3c saves it, and P0x2fdc forms
`(H + 152 + delta + d + length) mod 2^64`, with relative interval [152,6299].
PL at P0x2fe0 and TBZ at P0x2fe4 read the same bit 63. The retained B reloads
the pointer slot at B33792 and preserves its map identity through B33802;
the first refused operation remains B33804. The two instruction evidence
files and retained P/B hashes are preserved alongside this receipt.

Three Lean theorems pass: coordinate cancellation, the conditional high-bit
bound, and opposite predicate values for tagged TTBR1 representation words.
For a 25,632-byte object, a binding
`2^63 <= H <= 2^64 - 25632` suffices to prove bit63(H+offset)=1 for every
offset <=6299. This theorem explicitly assumes that binding; it does not
assert that the invocation supplies it. Python checks 1,561,592 tag/offset
combinations and 30 coordinate cases. All words are representation witnesses.

`map_value_intervals` currently selects facts from map type and value size
(`verifier_shaping.py:2662–2672`) and its in-object ADDS lowering uses constant
flags (`2775–2785`). Those fields alone provide no tag premise to extend
through this request's spills. No PL or TBZ replacement is made. This result
identifies a representation-contract gap and gives no new semantic refusal
judgment on P. Existing acceptances and refusals retain their recorded source.

## Exact next step

Bind the existing target kernel image identity to its matching configuration
and establish the per-CPU allocator's returned-tag invariant for that target,
covering its initial and dynamic chunks. Connect the resulting full-word
range and nonwrapping object extent to this invocation's `PointerOrigins`
entry. The conditional theorem here then discharges the measured high bit;
carry it through the recorded spills and lower both PL and TBZ. Generate
post-JJoagQ, compare with the retained B, claim/load a different B once, and
land a named-request gain before continuing to the other fourteen requests.

Raw evidence is `/workspaces/kprog-raw/atetframe74/`. No background jobs remain.
The restored worktree is saved and removed when this receipt is committed.

Saved candidate and worktree state: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe74-20261206T015612Z. Worktree removed; no background jobs.
