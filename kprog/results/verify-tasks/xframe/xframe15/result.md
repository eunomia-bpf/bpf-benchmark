# xframe15 single-entry per-CPU auxiliary storage

Snapshot: 2026-12-03 20:14Z. Candidate base: `99c2e2efcbefc20248dc87b8a0ad4e619f5a29bc` plus `candidate.patch`.
The candidate has 29 additions and 8 deletions in `kprog/verifier_range_shaping.h`.
It follows the design sentence: "?? stock eBPF verifier ??????????".
The single internal ARRAY holds 8192 auxiliary slots. The count comes from
`/workspaces/.agent-state/kprog-ck/build-x86/.config`, `CONFIG_NR_CPUS=8192`.
The slot index is `bpf_get_smp_processor_id() & 8191`; cell offsets are constant.
The loader requires a one-entry internal ARRAY and equal ELF/map extents.
The kernel ARRAY allocation check permits value sizes through INT_MAX.
`loader-size-contract.txt` records the source checks and kernel config hash.

| Application | Named | Master before accepted / refused / generation errors | Master after accepted / refused / generation errors |
|---|---:|---|---|
| Tetragon | 51 | 0 / 50 / 1 | 0 / 50 / 1 |
| Tracee | 9 | 0 / 9 / 0 | 0 / 9 / 0 |

The 14 xsleep requests belong to these 60 unique requests.
The 55 non-pilot requests retain their recorded verdicts.
Fresh pilot result: `post-EFJCpH` generated in 1176.0 seconds; bsame reports
changed B. Its scratch section is 1,900,792 bytes, SHT_NOBITS, flags 3.
One checker load refused it at B3, `invalid write to stack R10 off=-528 size=8`,
4 processed instructions, stack depth 456. Its retained load refused at B1,
offset -744, 2 processed instructions. The loader created and relocated the new
single-entry map and reached the stock checker.
The other four pilots remain pending in the current generation/load step.
`programs.tsv` distinguishes new pilot results, pending pilots and retained
cohort results; its after fields describe the candidate pipeline, not a landed
master census. Verification scripts: `2bd897813666ac8b475ef08c9d874681cc8c03e8`.
`first-verify-identity.json` records the revision used by the completed load.

The initial frontend attempt failed on a missed inline tag-array binding for
all five requests, before any B or checker load. The corrected candidate is
the retained patch; the failed attempt logs remain under `frontend-error-gen/`.

Production changes landed: zero. Performance runs: zero.
Raw run: `/workspaces/kprog-raw/xframe15/`.
Worktree: `/var/tmp/kprog-worktrees/kprog-xframe`, kept for its active generation.

Next: continue the existing generation PID 2850884 and finish
driver PID 2865358; read `generate.log`, `load-driver.log`
and `verdicts/` under the raw run. The finish driver compares each newly
generated B with bsame, skips the already loaded request, and loads the
remaining changed B once. Start from `pilots.tsv`, `candidate.patch`,
`source-identity.json` and `load-pilots.py`. Expected completion: approximately
20:45-21:15Z, depending on the remaining compiler jobs.
After the five pilot verdicts, a gain opens the 60-request cohort. With no
pilot gain, save/drop the worktree and record the five next first errors.
The current blocker to acceptance is the residual -528 stack write in
`post-EFJCpH`; reduce the remaining frame using the saved B and the x86
register/storage macros while preserving typed representatives.
