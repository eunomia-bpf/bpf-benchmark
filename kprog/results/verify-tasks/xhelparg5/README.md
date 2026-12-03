# User-string helper memory-effect candidate

Run xhelparg5, 2026-12-03. Candidate 7cff6d40d61ba22ec0cc2328b2dd678f4bf0b360, based on 2045653a2a, changes one production line (+1/-1) in kprog/x86/x86_sim_local_bpf.h. It uses the existing destination-write memory-effect binding for bpf_probe_read_user_str, retaining caller facts outside the destination interval. This follows kprog/docs/design.md's faithful ISA interpreter sentence. The candidate had zero acceptance gains and was saved, then its worktree was dropped. Master received zero production changes.

| Application and scope | Before accepted / requests | After accepted / requests | Generated | Changed B loaded | Same B retained | Gains | Losses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tracee, xhelparg4 cohort | 7/13 | 7/13 | 13 | 6 | 7 | 0 | 0 |
| Tracee, remaining-six task | 0/6 | 0/6 | 6 | 6 | 0 | 0 | 0 |

| Request | Before | After | New loads | Current refusing B | P offset |
|---|---|---|---:|---:|---|
| post-7t9BDI | refused | refused | 1 | 36365 | 0x11fb |
| post-BmIydG | accepted | accepted | 0 | - |  |
| post-GGEWu5 | refused | refused | 1 | 38780 | 0x3191 |
| post-GJJQGA | refused | refused | 1 | 34302 | 0x1137 |
| post-IJen2h | accepted | accepted | 0 | - |  |
| post-LfbSoQ | refused | refused | 1 | 144261 | 0x2bd7 |
| post-O6Ccyo | refused | refused | 1 | 64593 | 0x15f8 |
| post-UL37I6 | accepted | accepted | 0 | - |  |
| post-d0uhYQ | accepted | accepted | 0 | - |  |
| post-gkyVsF | accepted | accepted | 0 | - |  |
| post-lMhRCh | accepted | accepted | 0 | - |  |
| post-q5UtGl | refused | refused | 1 | 35316 | 0xfd0 |
| post-tWMlC2 | accepted | accepted | 0 | - |  |

The application-wide source census remains kprog/results/verify-census-x86/20261203T1140Z/ at 34201beeb3: Tracee 39 accepted, 126 refused, 2 load errors and 2 without P (169 requests). Current application totals belong to the coordinator census. This candidate changes no master acceptance counts.

Generation used the task worktree at 7cff6d40d61ba22ec0cc2328b2dd678f4bf0b360. bsame.py reported six changed B and seven identical B; only the changed B received one stock-verifier load each. P-comparisons.json records identical executable P and relocations for all 13 retained/new proof objects. The seven accepted requests kept their retained verdicts without loads. Loads used kprog/verify commit c6db3ef927932077af2c9cbe7b9507c483d222f9; shared HEAD at load was d0389dc983e535253de17a5ad2bd09ec0ffb1ba9. Worktree and shared verification-tool digests match and remained unchanged through the loads. One 3 GiB, two-vCPU guest ran two load workers on lab CPUs 8-19 with the baseline inner-map shapes. No timing run occurred.

The baseline first view is baseline-summaries.tsv, produced with vlog.py; after-summaries.tsv is the first view of the six new logs. refusal-windows.txt records each current refusal, register/branch state, prior helpers and inline DWARF. programs.tsv names every refusing B index and the native P instruction inherited from the retained proof mapping; executable P is unchanged. P-origins.txt and origin-and-store-windows.txt contain short native instruction windows.

The baseline bpf_probe_read_user_str calls globally cleared saved stack facts despite writing a map buffer. The candidate preserves those facts through that call. In post-7t9BDI, B23556 calls that helper with event_data_map R1, B23557-B23710 retains the tag 6 map case, and B23810-B23830 later clear facts again. P+0xe1c is mov DWORD PTR [rdx+r14*1+0x8a],eax. RDX is the scalar offset and R14 is the event_data_map pointer, but X86_SIM_L_EXEC_STORE passes the base-register tag (RDX, scalar) to X86_SIM_L_STORE_ADDR_TAGGED_OFFSET. Its scalar case clears all saved facts. The native map pointer saved at P+0x27a in [rsp+0x10] is reloaded as scalar at P+0x11dd and refused by bpf_get_current_comm at P+0x11fb (new B36365). next-diagnosis.txt records the transition. This is a B-side address-provenance loss, not a recorded P-side refusal cause.

post-q5UtGl reloads [rsp+8] at P+0xf9b, combines it with the offset at +0xfa0, adds 142 at +0xfa4 and stores a byte at +0xfd0; new B35316 still sees a scalar destination. The other current refusing instructions are post-GGEWu5 P+0x3191, post-GJJQGA P+0x1137 and post-O6Ccyo P+0x15f8 (bpf_get_current_comm R1), and post-LfbSoQ P+0x2bd7 (bpf_probe_read_user_str R1). Their exact remaining fact-clearing sites still need tracing. No remaining request is classified P-side by this receipt.

Saved candidate and commits: /workspaces/kprog-raw/worktrees-saved/kprog-xhelparg5-20261203T130411Z/. Raw products, scripts and full logs: /workspaces/kprog-raw/xhelparg5/. Validation: 13 successful generations, 13 B comparisons, 13 unchanged-P comparisons, six single loads, seven retained verdicts, unchanged verification-tool digests and git diff --check. The completed step is one generated and loaded candidate.
