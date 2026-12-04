# Arm64 auxiliary frame and fill-tail continuation

Active request: post-TNNfTY, Tracee vfs_writev_magic_return. Source P and the checker are unchanged.

| Application | Active requests | Accepted before | Accepted after |
|---|---:|---:|---:|
| Tracee | 1 | 0 | 0 |
| Tetragon | 0 | unchanged | unchanged |

The retained aframe45 B at 29f87edfb9c5c89677d4d8bd0e48cee0d67ecda9 refused at B19465, stack store -520. B at 6693b8cc33 has a 488-byte frame and refuses at B56833 on a fill-tail map-value interval. B at 4f0968bc00 passes that interval and refuses at the processing limit, B40457, 16777217 instructions. B at c774dfde23 refuses at B63307 on the partial-word lower interval. B at 57e15af0ab passes that interval and refuses at B43181 at 16777217 processed instructions. Every candidate stack depth is 488 bytes. Each new B was compared with its preceding retained B and loaded once under a shared-index claim. All four verdicts are indexed. The first load was completed by the predecessor session and recovered here.

The auxiliary lifetime check covers 3884 native instructions and 42795 clearing sites. Each of the three fill candidates passed 289344 exact-byte and extent comparisons with memset, including zero length, partial words, exact maxima and offsets 0 through 7.

Production candidates are saved, unlanded: d0e40995c6, 6693b8cc33, 4f0968bc00, c774dfde23, 57e15af0ab. The cumulative candidate changes two production files, 19 additions and 4 deletions. The worktree was dropped after no acceptance gain. validation.txt records the saved patch directory. candidate.patch applies to base 869e6ae1af. Raw objects, logs and manifests remain in /workspaces/kprog-raw/aframe46/. evidence.tar.gz retains compressed load logs, request contexts, verification-binary identity and lifetime input. No additional programs were generated or loaded.
