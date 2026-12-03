# Caller stack facts across copy and fill

Run xhelparg4, 2026-12-03. Generated-source commit 8bf060a9b3b1949421f209a4a65e5f62a918dd45; landed production commit 63ebdd669223b237bc1cd71c9bf488b85c7452bb. Loads used kprog/verify at 78330f95e9e3fa11bbcc52e6a97e450a63e04362; verify-tools-before.sha256 and verify-tools-after.sha256 match. The candidate changes pass 4 in kprog/formal/c/VerifierLoopShaping.h: 2 production lines added, 1 removed. Tagged stores retain their native write effects, call-frame cleanup and caller-saved register effects remain, and caller type facts outside those ranges survive. This follows the faithful ISA interpreter sentence in kprog/docs/design.md.

| Application and scope | Before accepted / requests | After accepted / requests | Generated | New B loads |
|---|---:|---:|---:|---:|
| Tracee, named cohort | 0/13 | 7/13 | 13 | 13 |

| Request | Before | After | First refusing B | P offset |
|---|---|---|---|---|
| post-7t9BDI | refused | refused | B36210 | 0x11fb |
| post-BmIydG | refused | accepted | B- |  |
| post-GGEWu5 | refused | refused | B38779 | 0x3191 |
| post-GJJQGA | refused | refused | B34145 | 0x1137 |
| post-IJen2h | refused | accepted | B- |  |
| post-LfbSoQ | refused | refused | B144975 | 0x2bd7 |
| post-O6Ccyo | refused | refused | B64425 | 0x15f8 |
| post-UL37I6 | refused | accepted | B- |  |
| post-d0uhYQ | refused | accepted | B- |  |
| post-gkyVsF | refused | accepted | B- |  |
| post-lMhRCh | refused | accepted | B- |  |
| post-q5UtGl | refused | refused | B35155 | 0xfd0 |
| post-tWMlC2 | refused | accepted | B- |  |

The source census is kprog/results/verify-census-x86/20261203T1140Z/ (34201beeb3). Its application-wide Tracee counts are 39 accepted, 126 refused, 2 load errors and 2 without P; 169 requests, 165 loaded. This session's counts cover the named cohort. Application-wide counts await the coordinator census.

All 13 generations succeeded. bsame.py compared every candidate against its retained B and reported different for all 13. Each changed B received one stock-verifier load. An initial guest exited while creating maps because INNER was omitted; no B was loaded there. guest-map-shape-error.log preserves that attempt. The completed guest used INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner, MEM=3G, VCPUS=2, CPUS=8-19 and two load workers. Full new loader/verifier logs and verdict JSON are in verdicts/. Raw generation products, commands and logs remain at /workspaces/kprog-raw/xhelparg4/.

vlog.py summaries are the first view of every log. refusal-windows.txt records the six current refusals, their register/branch windows and inline DWARF mappings back to reconstructed C and P. Four current refusals are bpf_get_current_comm R1 (post-7t9BDI P+0x11fb, post-GGEWu5 P+0x3191, post-GJJQGA P+0x1137, post-O6Ccyo P+0x15f8). post-LfbSoQ refuses bpf_probe_read_user_str R1 at P+0x2bd7. post-q5UtGl now refuses the native byte store at P+0xfd0, mov BYTE PTR [rdi+rcx*1],dl; B35155 reports R3 invalid mem access scalar. Its inline DWARF is x86_mem_access.h:93 with generated C callsite line 3680. The six remaining address origins and P-side versus B-side classification are pending.

Validation: generation 13/13, executable-B comparisons 13/13 different, one load each, 7 accepted and 6 refused, git diff --check passed. The named cohort had zero accepted programs before the change. Production landed and the task worktree was removed. No timing run occurred.
