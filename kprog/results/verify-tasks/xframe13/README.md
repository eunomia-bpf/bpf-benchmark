# xframe13: auxiliary-map feasibility and pilot storage measurements

The named PERCPU_ARRAY migration is blocked by the frozen loader's existing map support. No production change was made. No new B was generated or loaded. Baseline counts for the named cohort are retained:

| Application | Named | Before accepted/refused/generation-error | After accepted/refused/generation-error |
|---|---:|---|---|
| Tetragon | 51 | 0 / 50 / 1 | 0 / 50 / 1 |
| Tracee | 9 | 0 / 9 / 0 | 0 / 9 / 0 |

These are the cohort's retained baseline counts, not a new census of concurrent master changes. The stopped predecessor's attempts remain distinct: Tetragon 11 refused, 9 generation errors, 31 incomplete; Tracee 6 refused, 2 generation errors, 1 incomplete. All seventeen checker verdicts and their original logs are retained under `/workspaces/kprog-raw/xframe12/`; the one-line summaries are copied here. Fifteen refuse writes below -512; two reach 16,777,217 processed instructions. No retained B was reloaded.

The driver 2568804 and its recorded descendants 2573217, 2602892, 2602941 and 2619192 were ended by exact PID after saving their process tree and driver-log snapshot. The xframe12 worktree was already absent at finalization; its saved directory is recorded in `predecessor-saved-directories.txt`. The xframe13 measurement worktree was dropped after recording its source identity. No task background generation or load remains.

## Five pilot measurements

| Request | P byte arena, map bytes | P byte arena on B stack | Retained B auxiliary direct stack-access depth | Current-source declared saved-value cells |
|---|---:|---:|---:|---:|
| post-EFJCpH | 248 | 0 | 744 | 27 |
| post-Gx6qG2 | 216 | 0 | 1216 | 24 |
| post-MtIuQx | 360 | 0 | 592 | 45 |
| post-cFmuAG | 376 | 0 | 616 | 47 |
| post-JnVyYp | 408 | 0 | llc exceeds 4096; exact depth unavailable | 47 |

The generator at `source-identity.txt` was run only through source rendering on the five original request-native objects with the service's normal metadata normalization. Rendering stops before preprocessing or compilation; the script is `/workspaces/kprog-raw/xframe13/measure.py`. The generated preambles enumerate the arena size and saved-value cells. For the four retained B objects, ELF inspection independently confirms `.bss.kprog_stack` is SHT_NOBITS, writable/allocated, and exactly the listed arena size. The retained B's maximum negative direct r10 memory-access offset supplies the depth metric. This is a direct-access bound, not a complete attribution of backend spill slots. Register representatives, saved typed values, tags, and backend temporaries remain B-local stack users. The cell counts are declarations before optimization, not measured allocated bytes. Each retained B's actual generation commit is recorded separately in `measurements.json`; current-source rendering is not presented as newly generated B.

`post-JnVyYp` has no retained generated B. Its preserved predecessor llc diagnostic supplies the greater-than-4096 result; an exact allocated-frame split cannot be recovered from the removed MIR. Its 408-byte arena comes from the fresh source render.

## Frozen loader constraint

`kprog/libnativeloader/src/native_loader_trusted.cpp:2747-2785`, copied in `loader-evidence.txt`, recognizes writable B-owned storage only for the exact `.bss.kprog_stack` section. It requires an internal BPF_MAP_TYPE_ARRAY, key size 4, and one entry, and creates that ordinary ARRAY explicitly. A defined `.maps` relocation for a new B-owned PERCPU_ARRAY fails this path's section/map validation. Undefined map symbols require an existing trusted source-map binding; they do not create a new private map. `kprog/x86/x86_sim_local_bpf.h:173-176` already places P's byte arena in the supported map and keeps typed pointer representatives local. The four existing B ELFs and post-MtIuQx's verifier state demonstrate this existing map path.

The named step requires the loader to stay unchanged and conditions the migration on existing support for maps declared in B. That support is absent for the requested private PERCPU_ARRAY. No candidate was implemented against an unsupported loader contract. Consequently there is no new B pair for bsame, no changed B to load, no pilot gain, and no expansion to the remaining cohort. The standard checker and P remain unchanged.

## Exact continuation

Resolve the frozen-loader constraint with the coordinator before attempting the requested B-owned PERCPU_ARRAY representation. Start from the copied loader evidence and `kprog/x86/x86_sim_local_bpf.h`'s `.bss.kprog_stack` declaration, then `kprog/x86/micro-prog/generate_micro_sim_proofs.py`'s saved-value enumeration. If the loader remains frozen, the next compiler step must use its existing representation; identify which auxiliary scalar storage can be represented faithfully while keeping typed pointer/range facts available to the stock checker. The current evidence does not establish a correct scalar-map transformation. The coordinator chooses that replacement implementation step.

The prior candidates fdc01d865f85156f5fcfb1fcc409fc3765e55a28 and a79e10f1a5f6a92714db61ecc092aab376ded413 remain saved, unlanded; permanent patches are under `/workspaces/kprog-raw/xframe12/commits/` and the saved worktree directories. The cohort inputs are `/workspaces/kprog-raw/xframe12/requests.tsv`; five pilot inputs are copied here as `pilots.tsv`.
