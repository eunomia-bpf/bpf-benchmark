Production: f1204c09b0413a27c1fa8d799b6cd8852dec0db9 - Preserve typed RSP loads before scalar probe-read lowering (+2/-1 production lines), landed and pushed.
Completed step: post-7bhy3x generated once and loaded once, refused B2892 -> accepted, processed 41703 -> 123614, stack 440 -> 424.
Counts for the 68 selected requests, accepted/refused: Cilium 0/17 -> 1/16; OTel 0/2 -> 0/2; Tracee 0/49 -> 0/49. Other verdicts retained. Later-26 subset: Cilium 0/12 -> 1/11; Tracee 0/14 -> 0/14.
Cause: scalar-tagged RSP native offset mistakenly used the scalar fault-load helper; excluding RSP keeps typed stack reloads. P's cilium_lxc lookup at 0x7fc spills RAX at 0x804, reloads at 0x11bc, and TESTs at 0x11c1.
Six memory-first CMP/TESTs have no linker recovery entry; preserve their fault behavior.
Next exact step: select post-JQno3I and post-lDNzGx rows from /workspaces/kprog-raw/verify-separate-20261201/requests.tsv, generate fresh B at f1204c09b0 or descendant and stock-load each once. Start from kprog/results/verify-tasks/xscalar3/{programs.tsv,native-stack-evidence.txt,README.md} and kprog/x86/x86_sim_inline.h:x86_sim_inline_fault_load. Then continue remaining stores. All candidate raw data are /workspaces/kprog-raw/xscalar3/.
No active jobs or blockers. Worktree removed by wt.sh land. Receipt commit follows through csub/commit.sh.
