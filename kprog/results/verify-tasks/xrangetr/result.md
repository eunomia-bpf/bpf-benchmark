# Continuation

Production landed: 10fd2f20c2fa79d046f7c936726c234f06ea0b42. Generated-source commit: 90e86138fbf487e32b5a188780ee7c0bb29b5a74.
Tracee named: 0/8 -> 1/8. Expanded: 1/12 -> 2/12. Accepted losses: 0.

Next step: preserve P's unsigned 16-bit cursor cap across its branch join for post-9DzzgJ, post-AbkoOn, post-MvJzrl and post-nSmuIH. P caps at 27900; B presents 65535 with fixed destination offset 141. Start with causes.md, their *.after.state.txt, *.after.B.txt and *.candidate-P.txt; inspect kprog/verifier_shaping.py x86_unsigned_caps, kprog/verifier_range_shaping.h and kprog/x86/packet_bounds_ir.cpp guard projections. Keep P's cap and stores unchanged. Compare the next B using bsame.py stdout; claim and load only a changed B once. Preserve post-wupDSy and post-q9evfW acceptance.

For post-1JRXvY and post-nQ2pqw, establish the local zero facts across earlier writes and destination provenance. For post-6ZvgvX, start with post-6ZvgvX.source-initialization.txt: P saves a kernel qword at RSP+64 and later uses that stack address as its string source. A finite terminating-zero fact has not been established; its refusal stays recorded.

Raw output: /workspaces/kprog-raw/xrangetr/. No generation or load jobs remain. The task worktree was removed by the landing helper. A current-master census remains the application-count accounting step.
