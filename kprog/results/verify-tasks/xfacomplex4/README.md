# Tetragon nested scan iterator diagnosis

Session xfacomplex5, 2026-12-03, resumes xfacomplex4 and records its retained candidate loads. No generation or load ran in this session.

Candidate: source 36814bb768ecde6ea6aa2e63eb3e4a1ded8027de plus /workspaces/kprog-raw/xfacomplex4/candidate3.patch.
The resumed patch equals candidate3.patch: SHA-256 c2d5d15aa33561b7624d20c17471c738d4f91b64d56135204b591be327e52326.
Candidate diff: four production files, 191 insertions and 15 deletions. Production changes landed: zero.
Loads used verification implementation c6db3ef927932077af2c9cbe7b9507c483d222f9. The generation receipt names 7af777daa2130dff6b77289e410a0e3e1cdbb473 for kprog/verify.
The retained before/after hashes of run_guest.sh and verify_guest.py agree.

| Request | Prior checker result | Prior B index | Prior processed instructions | Candidate outcome |
|---|---|---|---|---|
| post-0s9h2j | refused: sequence of 65537 jumps | 7658 | 5912942 | load-error, rc=-9 |
| post-5K7kE9 | refused: sequence of 65537 jumps | 7869 | 6159849 | load-error, rc=-9 |

Tetragon named targets: 0/2 accepted before, 0/2 demonstrated accepted after.
Earlier retained Tetragon application baseline: 35 accepted requests. No application census ran here. Other applications have no new results.

## Candidate and native evidence

The candidate wraps scan bodies in bpf_repeat(512) and bpf_repeat(8388608), a product of 2^32. Both retained B objects contain bpf_iter_num_new, bpf_iter_num_next and bpf_iter_num_destroy symbols. The retained iterator-source.txt excerpts show the nested form in cloned native call contexts.

For post-0s9h2j, PC 0x168b copies EDX into EBP; 0x1695/0x1697 handles zero length before the scan. RCX starts at 0x16cb; 0x16cf/0x16d2 increment RCX/RDX; 0x16d5/0x16d8 exits on RCX == RBP.
For post-5K7kE9, the corresponding PCs are 0x16e7, 0x16f1/0x16f3, 0x1727, 0x172b/0x172e and 0x1731/0x1734.
The preceding native-length diagnosis records the mutable 32-bit loads at 0x9ca and 0xa26. The baseline log tails retain R6 upper bound 0xffffffff and R1=13097/13095. The wide scan range originates in P. P remains frozen.

## Load interruption and disposition

Both verdicts3-load and verdicts3-serial contain rc=-9 for both requests.
The serial guest used 3 GiB and one load worker. Its dmesg.log lines 472-503 place the first OOM inside copy_verifier_state, is_state_visited, do_check and bpf_prog_load. Lines 642-643 identify verify-b PID 1200 as the first killed process; lines 816-817 identify PID 1201 as the second.
The timestamps are 19.959886 and 36.960382 guest seconds. Candidate logs provide no refusing B instruction or processed count. These attempts supply load errors; candidate acceptance remains unresolved.

Evidence: /workspaces/kprog-raw/xfacomplex4/resume-diagnosis.json contains per-request P/B hashes, iterator symbols, baseline register-state tails, load records and OOM stack evidence. resume-vlog-summary.tsv contains one-line load summaries. Raw objects and logs remain in that directory.

The candidate has no demonstrated gain. wt.sh drop preserves its complete patch under /workspaces/kprog-raw/worktrees-saved/; drop-resume.log names the saved directory.
Next: investigate state convergence in the nested iterator representation before constructing another B candidate. Start from candidate3.patch, patch-iterator.py, resume-diagnosis.json, both iterator-source.txt excerpts and /workspaces/kprog-raw/xfacomplex/native-loops.json. Preserve native zero-length handling and equality exits across the full loaded 32-bit range. Generate and load a changed B once per request.
