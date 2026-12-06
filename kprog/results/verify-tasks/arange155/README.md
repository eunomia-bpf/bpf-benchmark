# arange155: recovery of the retained counter diagnostic

The arange154 diagnostic collection remains absent locally. Its relay launch returned PID 2052164 with exit status 0. The preceding local server PID 475132 is running on port 19854 at the observed pod address 10.42.1.20. No new counter diagnostic, B generation, B load or verdict-index claim was started.

Relay request arange155-1.sh requests only the existing worker and guest status and short log tails. Relay request arange155-2.sh queues collection of existing diagnostic artifacts and logs through port 19855. Both requests were pending when this receipt was written. The recovery worker records process command lines and B/image hashes; it transfers existing artifacts without invoking the guest. The local collector extracts regular basename files, runs the preceding analyzer only when its existing diagnostic archive is present and analysis.done is absent, and stops its own upload server on completion. The three recovery scripts passed Python syntax parsing. Raw evidence stays under /workspaces/kprog-raw/arange155.

The saved source chain was restored on master 214894f716 in the task worktree as 73534d86a0 and c592ecf24a. Merge resolutions retained current master's independent saved-tag handling. These are saved restoration commits, not a newly measured candidate; no production change landed. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-arange155-20261206T233647Z. The joint lowering change depends on the missing counter histogram.

Counts before -> after: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6; arm64 census reference 263/349 -> 263/349; named requests 0/4 -> 0/4. Retained verdicts and frames remain unchanged: the post-3JT6pR/post-7d0EC6 pair at fbeb27cf07 has a 504 B frame and processing-limit refusals; the post-fSeJSO/post-pzCbRM pair retains its earlier 472 B frame and refusals.

The next step and pending process paths are in result.md. The session ends under the no-wait rule with relay collection pending.
