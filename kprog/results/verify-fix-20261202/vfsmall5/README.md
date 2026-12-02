# Small refusal groups, 2026-12-02

The 15 selected programs were regenerated from the shared checkout at
b0850a64929cce5b111f5c905b38444d384e96b5 and loaded separately with
`kprog/verify`, real recorded map shapes, and the existing x86 verification
kernel. Generation used two workers on CPUs 14-15. The guest used two vCPUs
and 5 GB. All 15 generated successfully; all 15 were refused.

| Selected application | Baseline accepted / P | Refreshed accepted / P |
|---|---:|---:|
| OTel | 0 / 1 | 0 / 1 |
| Tracee | 0 / 10 | 0 / 10 |
| Tetragon | 0 / 2 | 0 / 2 |
| BCC | 0 / 2 | 0 / 2 |

`programs.tsv` gives every selected program, both errors, and its refreshed B
instruction. `selected-verifier-logs.tar` retains
the new results. Raw generation outputs and scripts are at
`/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall5/`.

## Current refusal sites

- Seven Tracee programs now stop at scalar memory reads. `trace_do_sigaction`
  and `trace_security_task_setrlimit` stop after `bpf_get_current_task`, on a
  raw 32-bit read at returned address +44 (B instructions 188 and 178).
  Their earlier modified-context errors are later sites.
- BCC `inet_sock_set_state` still stops at a 16-bit context read after adding
  30 to the context pointer (B instruction 89). The retained fixed-context
  load draft is at
  `/workspaces/kprog-raw/drafts/verify-fix-small-20261202-src-vfsmall3-tracked-vs-329f9317d2.patch`.
- Tracee `cgroup_skb_ingress` and `cgroup_skb_egress` stop at a 64-bit read
  from kernel-context offset 168 (B instruction 42). The recorded P reads
  that offset at native instruction 0x28. The entry ABI correspondence is open.
- OTel `perf_go_labels` now stops at `bpf_probe_read_user` with an unbounded
  destination (B instruction 2879). P tests its label index against 10 at
  0x7df and shifts its copied index by six at 0x82b before the helper call.
- Tetragon `event_execve` now stops on B stack offset -520, size 8, at
  instruction 3. Its entry allocates 184 bytes after six register pushes.
- Tetragon `execve_map_update` retains the 65537-jump refusal. P contains the
  loop limit 0x8000 at native instruction 0x53. It stays declined.
- BCC `block_rq_insert` retains the context-offset-8 refusal. P's branch at
  0x94 reads that offset; the supplied tracing target has one argument.
- Tracee `lkm_seeker_proc_tail` retains the arena-end refusal: value size 248,
  offset 248, size 1, matching its P-side record in 88b2cd4253.

## Retained-B whole-corpus control

All 388 retained B objects of the 2026-12-02 baseline were loaded separately
again with the same recorded map shapes. Their generator source is
58195ec653; the baseline records the tool at 5645855f3c. Two guests used one
vCPU and 3 GB each, pinned to host CPUs 14 and 15, with two loads per guest.

| Application | Prior accepted / P | This control accepted / P |
|---|---:|---:|
| OTel | 2 / 14 | 2 / 14 |
| Tracee | 17 / 167 | 17 / 167 |
| Tetragon | 17 / 117 | 17 / 117 |
| BCC | 19 / 25 | 19 / 25 |
| Cilium | 33 / 64 | 33 / 64 |
| Katran | 0 / 1 | 0 / 1 |
| Total | 88 / 388 | 88 / 388 |

Every per-program status matches the baseline. Three additional requests
have no recorded P. `control-verdicts.tsv` and `control-verifier-logs.tar`
retain this control. This control uses the retained baseline objects; the
15-program table above uses the refreshed objects. A fresh whole-corpus
regeneration remains pending.

## Proof-object retention

Commits 5b1907443e and 559f031741 retain the architecture-specific native proof
object alongside B and update its manifest path before deleting compiler
scratch. Fresh generation of BCC `block_rq_insert` retained its proof object;
the scratch directory was removed, and the verifier returned its existing
context-offset-8 refusal. Its B executable sections equal the earlier fresh
B. The verification-only loader returns before consuming the native proof
object; this change corrects the retained artifact bundle. The Arm64 filename
was checked against its specializer; Arm64 generation was not run here.

## Next work and blocker

Shared generation leases blocked the exclusive window,
including a 225-input follow-up batch. The queued context trial was withdrawn
before acquiring that lease or editing source. The shared simulator and
specializer have no changes from this task.

The next compiler step is to retain the fixed displacement in the BCC context
load, check `inet_sock_set_state`, check all 25 BCC programs, and regenerate
and check the whole corpus. The scalar-read sites, OTel index range,
Tetragon B frame, and SKB entry ABI remain separate compiler investigations.
