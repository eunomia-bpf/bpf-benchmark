# Typed-copy helper first-load continuation

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r (Tracee).

Source and verification source: b6ed7bcda42aed3f0a809179c6ca0752e1bd0717, unlanded. Candidate chain: a48c2fcdc9 (share counted-copy iteration in the existing typed memory helper), b6ed7bcda4 (emit the typed probe and copy body as one static helper). Earlier focused checks retain 57,330 native and 81,920 helper cases passed.

The predecessor finish driver ended after its transfer request used 10.42.1.21:20204. The relay response records curl exit 7 before any remote worker started. The current pod address is 10.42.1.19. The local transfer endpoint returned HTTP 200 for the corrected worker script. The original worker script is preserved as /workspaces/kprog-raw/aframe204/load-original-10.42.1.21.py.

The generated B and prior comparison are retained: different executable sections, relocations and BTF. Its existing aframe204 first-load reservation remains key 1adf7c55d240a19827f96755670f410236fece817ac3e2c24c1dc33221b6da9c. This task issued no claim, generation or guest load. A read-only index lookup has no verdict yet. No new checker log exists to summarize.

Relay requests aframe209-1.sh (inspect prior worker/output) and aframe209-2.sh (resume the interrupted dispatch) are queued. The resume checks for an existing worker or guest output before starting anything and uses the existing aframe204 reservation. The request fetches the corrected worker and starts it detached. At receipt time neither request has a response; no remote PID is available. Transfer server PID 47967 remains running. The saved predecessor worktree is /workspaces/kprog-raw/worktrees-saved/kprog-aframe204-20261206T142407Z; its task worktree was removed.

Counts before -> after: named Tracee 0/1 -> 0/1; supplied Tracee 139/169 -> 139/169; supplied arm64 263/349 -> 263/349. These counts retain the prior receipt; no application census was run. Retained B at 866b1c92ca remains refused. B at b6ed7bcda4 has no verdict yet.

Exact next step: inspect spark-relay/res/aframe209-1.out and aframe209-2.out; the latter reports the remote worker PID. The worker normally produces /workspaces/kprog-raw/aframe204/aframe204-000-result.tar.gz about 10 minutes after dispatch. Once that archive exists, run python3 /workspaces/kprog-raw/aframe209/collect.py < /dev/null. This runs only the predecessor collection function, validates archive identities, summarizes the new load with vlog.py, and adds its verdict under the existing claim. It never compares, claims or dispatches another load. On acceptance restore the saved candidate chain in a fresh aframe continuation worktree, supply current freeze-open evidence, and land. On refusal map its first refusal instruction to P and make the next measured lowering change. Preserve all prior verdicts.

Blocker: relay dispatch/result pending. No timing or paper work was performed.
