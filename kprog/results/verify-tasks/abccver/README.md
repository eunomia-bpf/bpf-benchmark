# arm64 BCC mapped-global read model

Candidate source: `0fbe5fb8bbb5085cd02387ce618039de9dcee83a` plus `candidate.patch` (7 additions,
2 removals in `kprog/arm64/arm64_sim_local_bpf.h`). The production patch is
saved for landing after the required worktree commit helper supports detached
worktrees. This receipt changes result files only.

| Application / program | Baseline accepted | Candidate accepted |
|---|---:|---:|
| BCC | 22 / 23 | 23 / 23 |
| `block_rq_insert` | 0 / 1 | 1 / 1 |
| Other BCC programs | 22 / 22 | 22 / 22 |

Each candidate verdict comes from newly generated B and one stock-checker
load per program. `verdicts.tsv`, per-request JSON/logs and `evidence.json`
retain the verdicts, input digests and generation identities. The verification
tool revision is `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
The Spark1 KVM guest ran kernel `7.0.0-rc2+`; its BTF SHA-256 was
`7480b3e2929d56059186bf117aa5121861354abd0e8d2f1f4253d19498566338`, matching the generation target.
The target load resolved `LINUX_KERNEL_VERSION` to `00000700` (7.0.0).

P's version read is `0xb8: ldr w8, [x8]`; its comparison selects the legacy
`0x10c: ldr x8, [x19, #8]` only below 5.11, as recorded in
`../abccctx/README.md` (receipt commit `03a7a3d001`). P is unchanged.
The candidate treats a null map-value base as the existing native read fault
and a nonnull map-value base as mapped memory. Ordinary B loads retain the
stock checker's bounds checks. The generated B loads the actual version at
instruction 39 and compares it with `0x50b00` at instruction 44; the old
context-read branch remains represented and is unreachable for this guest's
frozen global. `bpf-version-branch.txt` records that sequence.
This follows design.md: specialize the faithful interpreter to P and let the
stock checker perform its usual analysis. No P, kernel, checker, benchmark,
performance setting or verification-tool code changed.

An earlier direct-clang generation omitted the required stock-input include;
its target load returned rc 2, `BPF_MOV uses reserved fields`. Its inputs,
generation records and verifier output remain under
`/workspaces/kprog-raw/abccver/gen-headers/` and `affected-verdicts/`.
The stock-wrapper B is a distinct artifact. No retained B was reloaded to
reconfirm a verdict. Raw artifacts are under `/workspaces/kprog-raw/abccver/`.

The required `csub/commit.sh` changes directory to the shared tree and updates
`refs/heads/master`; task rules require a detached worktree commit before
`wt.sh land`. The production patch therefore remains unlanded. The task
worktree is dropped with its diff saved, and this receipt is committed through
the prescribed shared-tree receipt path. Next: make the authorized commit
helper worktree-aware, apply the saved patch in a fresh task worktree, and
land it for the coordinator's master census. Candidate counts do not update
master counts.
