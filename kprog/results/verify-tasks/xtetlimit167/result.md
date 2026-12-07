Completed verdict step for candidate 36cb6fe769c0bafc25582c4c8384dac4a2e6d1cb (unlanded).
Tetragon: 0/14 before, 0/14 after. Representatives: 0/2 before, 0/2 after. Other applications outside scope.
post-13aOPX: changed B, one first load by xtetlimit166, refused B22474/P0x2244 after 33,297 processed; stack 440 B, frame 448 B.
post-1O5BCt: changed B versus prior candidate, matching indexed B/context retained the same refusal; zero loads.
Earlier refusal was B22474/P0x2244 after 33,297 processed. Candidate source preserves P's 0..1000 compared low word and flags, but emitted B22400 reloads an unconstrained u32; alignment reaches 0xfffffffc. BTF, checker excerpts and source interval recorded in instruction-evidence.json.
Prior focused checks: 21 passed. This task performed zero reruns, claims or loads.
Saved/dropped xtetlimit166 at 2026-12-07T08:16:04Z; patch directory /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit166-20261207T081604Z/. Compiler scratch removed; raw evidence retained. No running background PIDs.
Exact next step: restore saved 36cb6fe769 in a fresh task worktree; preserve the compared low-word SSA interval through emitted P0x223e/0x2241 into P0x2244, retaining flags and frame <=512 B; generate the two still-refused representatives, compare with xtetlimit166 retained objects, load changed newly reserved B once. Expand to twelve remaining requests only after a representative gains.
Blockers: none external. Production change not landed because neither representative gained.
