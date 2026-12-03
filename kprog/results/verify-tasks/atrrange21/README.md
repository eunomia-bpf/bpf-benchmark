# arm64 Tracee range-group continuation

Two completed B generations from the retained atrrange20 process were each loaded once in a Spark1 KVM guest. Source commit: 91594c824c2cf5005447f0d231e774d7395ae17d. kprog/verify revision: c6db3ef927932077af2c9cbe7b9507c483d222f9. The guest reported ATRRANGE20_GUEST_STATUS:0 and powered down. The verification tool and production generator have no changes in this step. manifest21.json records input, B, proof and loader hashes.

| Request | Baseline | New B | Processed before / after |
|---|---|---|---|
| post-B0KoCB | refused, B6038 | refused, B43438: invalid write to stack R10 off=-520 size=8 | 3235 / 5875 |
| post-B8AtyB | refused, B5156 | refused, B31377: invalid func unknown#-1 | 307671 / 11158 |

post-B0KoCB reaches a compiler spill at B43438, *(u64 *)(r10 -520) = r5, immediately before B43439 calls bpf_probe_read_kernel (113). The register/branch context and B debug lines identify arm64_sim_local_bpf.h:1512. The checker records auxiliary stack depth 504 and refuses the write at -520. aframe-routing21.tsv routes this request to aframe. This is a B auxiliary-frame refusal; a P-side defect has not been established.

post-B8AtyB reaches B31374 w2 &= 255 with R2=0, takes B31375 w2 != 10, and calls unknown#-1 at B31377. The debug location is generated trusted_arm64.bpf.c:4486. The auxiliary stack depth is 424. A P-side defect has not been established. The generated C build product was already removed by generation; the B debug context and full checker log are retained.

| Application / scope | Before | After this step |
|---|---|---|
| Tracee named batch | 0/2 accepted | 0/2 accepted |
| Tracee original range group | Baseline 0/21 | Retained 1 accepted, 4 refused, 16 not loaded on current base |
| Tracee full application | Baseline 62/154 | Current full census unmeasured |
| Tetragon | Baseline 49/114 | No new loads; current full census unmeasured |
| Katran | Baseline 1/1 | No new loads; current full census unmeasured |
| Cilium | Baseline 10/27 | No new loads; current full census unmeasured |
| BCC | Baseline 22/23 | No new loads; current full census unmeasured |
| OTel | Baseline 4/6 | No new loads; current full census unmeasured |

post-OS7OZf retains the atrrange19 acceptance without reloading. post-RWetOk and post-3mXO9a retain their atrrange20 refusals without reloading. This step records the first loads of post-B0KoCB and post-B8AtyB. There were zero timing runs and zero production changes.

At 2026-12-03T07:32:13.523308+00:00, launcher 1463966 and generator 1463968 continue in kprog-atrrange20. Preserve the worktree while generation is running. Its source is 91594c824c2cf5005447f0d231e774d7395ae17d, creation 2026-12-03T07:04:47Z, three-hour deadline 10:04:47Z. post-BaOvv0 and post-FALQqL have not been loaded. When generation.rc exists and the processes exit, package those existing generated outputs and load each once, then drop atrrange20 with wt.sh. The 14 rows of pending.tsv have not started; remaining-load21.tsv includes those plus these two. Start further generator corrections in a new task worktree on master.

Next diagnosis entry points: aframe-routing21.tsv, load-diagnostic21.json, post-B0KoCB-B-debug-context.txt, post-B0KoCB-generator-context.txt, post-B8AtyB-B-debug-context.txt. Current raw records and generation products: /workspaces/kprog-raw/atrrange20/. No P-side cause or acceptance gain is claimed.
