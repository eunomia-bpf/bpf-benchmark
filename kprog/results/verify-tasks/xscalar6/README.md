# x86 scalar-access instruction inventory and stack-slot diagnosis

This step maps the 88 scalar-access refusals in `kprog/results/verify-census-x86/20261203T1140Z/` to native instruction kinds and diagnoses one shared translation defect. Analysis worktree source: `7abe4729e9`. Retained B generation source: `10bc606d7d8e499568df55f2004dc3906a2ffda0`; retained loads used verification utility `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Raw analysis: `/workspaces/kprog-raw/xscalar6/`.

The scope is the named requests' translation and retained checker evidence. This step changes receipt files only. Production lines: 0; test lines: 0. The worktree was dropped after diagnosis. Each request keeps its existing refusal; this step performed zero generations and zero loads.

| Application | Named requests | Before accepted | Retained after accepted | Direct stores | Copy stores | Memory tests | Memory comparisons | Division fault paths |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cilium | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| otel | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| tetragon | 15 | 0 | 0 | 14 | 0 | 0 | 0 | 1 |
| tracee | 66 | 0 | 0 | 49 | 2 | 11 | 4 | 0 |
| Total | 88 | 0 | 0 | 63 | 2 | 11 | 5 | 7 |

These are scoped retained counts, rather than a new application census. The source census reports bcc 24/25, cilium 57/64, katran 1/1, otel 12/14, tetragon 50/116 and tracee 39/165 accepted/loaded, totaling 183/385. This step adds no new verdict.

## Evidence method

`vlog.py` produced `/workspaces/kprog-raw/xscalar6/vlog-summary.tsv` before instruction-level inspection. `inventory.tsv` records every request's B index, refusal, processed count, native instruction, BTF source line/text, retained log and compiler/utility commits. `classify.py` in the raw directory decodes retained BTF line records and renders C from retained proof objects using the task worktree generator; the rendered C is an intermediate. Its macro text and line number are matched before resolving the enclosing native label. The last diagnosis record for each request is in `diagnoses.jsonl`.

Shared inlined memory routines can have their parent source location after the refusing B instruction. For the memory tests, the following source statement identifies TEST rather than the preceding branch or stack reload. All 88 requests have an instruction mapping. The two copy stores map to the native CALL and its emitted copy macro. The seven division entries identify an emitted fault branch; their P-side versus B-side cause remains to be decided. Instruction classification alone is not a P-side conclusion.

## Fourteen Tetragon stack-slot provenance losses

`post-13aOPX`, `post-1O5BCt`, `post-CVkkMc`, `post-GIKKxi`, `post-HYWbzh`, `post-KzYFSe`, `post-PWQsMX`, `post-SDoTDD`, `post-WjFOXp`, `post-dUggZd`, `post-f3Oqu3`, `post-iViDqz`, `post-kFExon` and `post-yh4dPf` have the same native sequence and checker transition. Per-request evidence is retained in `/workspaces/kprog-raw/xscalar6/tetragon-provenance.json`; all 14 evidence chains were checked.

P forms an address within its map value, saves it in its native stack, then reloads and uses it:

```text
0x3e4: lea rdi,[r14+0x5f78]
0x3f3: mov QWORD PTR [rsp+0xb0],rdi
0xde5: mov rax,QWORD PTR [rsp+0xb0]
0xded: mov DWORD PTR [rax],0xffffffff
```

The retained stock-checker state immediately before this region still identifies `r14`'s map-value representative as `map_value(map=process_call_he,ks=4,vs=25632)`. The saved target offset is 24440. B reloads the saved native-stack word from a map-backed arena, obtains a scalar and reaches the failing store:

```text
B21208: r3 = map_value(map=.bss.kprog_stac,ks=4,vs=280)
B21210: r4 = *(u64 *)(r3 +176) ; R4=scalar()
B21253: r1 = r4               ; R1=scalar(id=65)
B21256: r2 = r1               ; R2=scalar(id=65)
B21668: *(u32 *)(r2 +0) = r4
R2 invalid mem access 'scalar'
```

Each retained load processed 5242 instructions and reported stack depth 456. This establishes a B-side loss of the native saved map address at this first refusal. The standard checker correctly rejects the resulting scalar store. Acceptance after preserving that provenance remains to be measured; later refusals are unknown.

## Next step

Start from `inventory.tsv`'s 14 Tetragon rows and `tetragon-provenance.json`. Create a fresh task worktree with `wt.sh new xscalar6`. Investigate the shared frame-allocation representation together with `kprog/x86/micro-prog/generate_micro_sim_proofs.py:1393` and `:1461`, `kprog/x86/x86_sim_local_bpf.h`'s native-stack value cells, and the call/copy transitions that may erase those cells. Preserve the existing map identity across the native stack save/reload in B, following the design's faithful-interpreter verification step. Generate the affected requests from that worktree, compare each new B with its retained B using `bsame.py`, and load each changed B once with the existing per-program tool. Record subsequent refusals. Land only after the named programs gain without losing accepted programs among them. Continue the remaining store and read diagnoses from the inventory.

No operational blocker occurred. Implementation and candidate validation remain outstanding.
