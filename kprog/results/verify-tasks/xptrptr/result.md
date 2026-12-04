Task xptrptr completed the cause-recording branch. Zero production changes landed.
Baseline source 1cf2ba037550d7507f11ce20a6fcd2260204a696: different from census; first load refused B26343 pointer += pointer after 926 instructions.
Empty-barrier candidate: same B; retained refusal; zero loads.
64-bit identity-move candidate: different B; first load refused B26488 map value off=200 size=1 value_size=200 after 730051 instructions.
P 0x1f39 reads task_info_map+52+index; index=148 reaches the first byte beyond that map. Preserve this refusal.
Next assigned step: audit the native recovered-read extent at P 0x1f39. Start with README.md, P-read.txt, candidate2-refusal.txt, candidate2-B-refusal.txt, candidate2.patch, context.json and artifacts-manifest.json in kprog/results/verify-tasks/xptrptr/.
Landing blocker: the named request remains refused for a concrete out-of-map access. An acceptance-preservation cohort was not run because the candidate did not meet named-request acceptance.
Worktree saved to /workspaces/kprog-raw/worktrees-saved/kprog-xptrptr-20261204T061354Z/ and removed. All task PIDs finished. No pending background finish time or outstanding verdict claim.
