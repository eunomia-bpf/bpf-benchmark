# arm64 Tracee remaining retained-generation first loads

The final two outputs from atrrange20 generation were each loaded once in one Spark1 KVM guest, with two concurrent loads. Run: arm64_qemu_corpus_19700101_000002_713901. Generation source: 91594c824c2cf5005447f0d231e774d7395ae17d. kprog/verify revision: c6db3ef927932077af2c9cbe7b9507c483d222f9. Guest driver revision: 8991e944c9c63730bac0b60e84d43ad8ffc7a415. The guest reported ATRRANGE20_GUEST_STATUS:0 and powered down. manifest23.json records checked P, B, proof, loader, controller and transport hashes. These are first loads of the retained generated B. Production changes: zero. Timing runs: zero.

| Request | Baseline | First load of retained B | Processed before / after |
|---|---|---|---|
| post-BaOvv0 | refused, B16982 | refused, B16889: invalid write to stack R10 off=-520 size=4 | 28136 / 4639403 |
| post-FALQqL | refused, B5801 | refused, B16534: BPF program is too large | 139653 / 16777217 |

post-BaOvv0: the checker tracks r7 in [1,4095], r2 in [12289,16384], masks r6 to 16383 and forms a pointer into bufs (32768 bytes). B16888 sets w1=0; B16889 stores it to *(u32 *)(r10 -520) and is refused. Debug information locates the auxiliary-frame spill at generated trusted_arm64.bpf.c:3478; nearby code tests the tag against 10 and 4. Reported stack depth is 512. aframe-routing23.tsv and routing23.tsv route the auxiliary-frame refusal to aframe. A P-side defect is not established.

post-FALQqL: the checker reaches B16534, r4 ^= -1, at the processed-instruction limit (16777217 processed, limit 16777216). B16515 narrowed r4 to bits in 0x800000; B16519 subtracts r4>>7 and B16520 merges r4, while B16526-B16531 compute the related mask with r6=0. Debug information locates B16534 at generated trusted_arm64.bpf.c:2800. Reported stack depth is 504; total states 165424, peak states 6841, max states per instruction 14. This records the complexity refusal and its terminal state. The causal P/B expansion needs diagnosis; a P-side defect is not established.

| Application / scope | Before | After this step |
|---|---|---|
| Tracee named batch | 0/2 accepted | 0/2 accepted |
| Tracee original 21-program range group | Baseline 0/21; retained 1 accepted, 4 refused, 16 outstanding | Retained 1 accepted, 6 refused, 14 outstanding |
| Tracee full application | Baseline 62/154 | Current full census unmeasured in this step |
| Tetragon | Baseline 49/114 | No new loads |
| Katran | Baseline 1/1 | No new loads |
| Cilium | Baseline 10/27 | No new loads |
| BCC | Baseline 22/23 | No new loads |
| OTel | Baseline 4/6 | No new loads |

The retained group includes post-OS7OZf accepted in atrrange19 and four refusals in atrrange20/21. The counts combine those recorded runs and source revisions. Baseline application counts come from verify-baseline-arm64-20261202/head/groups.md. New diagnoses and receipt records live in /workspaces/kprog-raw/atrrange22; original B objects remain in /workspaces/kprog-raw/atrrange20/gen.

Generation completed with rc=0 and PIDs 1463966/1463968 exited. wt.sh dropped the completed atrrange20 worktree (saved as worktrees-saved/kprog-atrrange20-20261203T080723Z) and the clean atrrange23 worktree (saved as worktrees-saved/kprog-atrrange23-20261203T080826Z). The step ends after the two first loads and refusal diagnoses. No generation or load remains running for this task.

Next: create a fresh task worktree on current master; generate post-B8AtyB plus the 14 rows in remaining-load23.tsv with that worktree's gen.py, then load each newly generated B once. post-B8AtyB predates the e844148e79 whole-word tag correction. Route post-BaOvv0 to aframe using its retained B and context files. Diagnose post-FALQqL's generated mask expansion from trusted_arm64.bpf.c:2800 before choosing a semantics-preserving generator correction.
