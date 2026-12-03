# Katran partial-register lowering

`balancer_ingress`, x86 request `x86_kvm_corpus_20261201_131259_535375/post-nviD7W`:
0/1 accepted in the retained vfsmall17/rotate census; 1/1 accepted on the
new B generated from source parent `e9d0bfd40b5b840144b41f04541f06d8fba139a6`
plus `anchored-only.patch`. Native P retains SHA-256
`2cd161cd41335b50a7abda503a5bddf8ddd5064625e7dafbe5e2de330e6f4ae5`.

The retained vfsmall17/rotate B ended with 16,777,217 processed instructions
and 819,664 total states. The new B was submitted once with the recorded map
shapes through kprog/verify. The stock checker accepted it with 1,433,710
processed instructions, 74,207 total states and 304 stack bytes.

At native `0x1211`, `mov bpl, 1` writes the low byte of RBP. The initial
private-tag candidate exposed B18206, an addition of the native stack base
before the STACK tag test, when RBP carried the fallback-cache map pointer.
The final change uses the existing type-local stack addition in the 8-bit and
16-bit register-write arms, keeping the addition inside its existing type arm.
The tag-binding declaration retains its source-parent spelling.
This follows kprog/docs/design.md compilation step 2, specializing the
faithful interpreter to P and submitting B to the stock verifier.

The standalone UBSan semantic check passed 599,040 whole-state cases across
15 destination registers, 13 tags, low/high byte writes and 16-bit writes.
The existing stack-cell-tags check passed. The existing inline-binding
check reaches case 9,072 and exits 1 on both the source parent and candidate.

`counts.tsv` records Katran's named-program count and the separate candidate
and master totals. The production patch is preserved for landing; master
retains the preceding generator. `attempts.tsv` records
the generated candidates and their individual verdicts. `generation.json`,
`identities.txt`, `verdict.json` and `verifier.log.gz` retain the source and
load identities. The other applications remain assigned to the coordinator's
master census. Raw generation errors, guest-start errors, outputs and logs
remain under `/workspaces/kprog-raw/xkatran/`.

The task worktree is dropped after preserving the patch and receipts under
`/workspaces/kprog-raw/xkatran/receipt/`. Landing is pending: csub/commit.sh currently changes into the shared tree
and updates refs/heads/master, whereas COMMON.md requires this task's edits
and commits to stay in its detached task worktree until wt.sh land.
