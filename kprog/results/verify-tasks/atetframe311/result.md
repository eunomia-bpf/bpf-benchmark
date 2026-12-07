atetframe311: native interval traced; scalar already transported full-width

No production commit or landing. Native substring length is [1,0xffffffff], loaded at P0xbc0 and zero-extended at P0x1ad4; P0x1adc excludes zero. The [0,4095] mask at P0x176c belongs to a separate callee and does not bound this argument.

Retained B reaches fp-344 through two u64 stores, B31850/B60927, from u32 header loads. B53851 checks zero. B54088/B54093 reload the complete scalar; no narrower native interval is lost there. The existing B comparison is same; zero generations, claims, loads or captures.

B at 51466d1844 remains refused B54705 / P0x1b3c: 3,400,277 processed, 65,537 jumps, frame 416 bytes; verification commit f55068655d978551b0ed876817f976d2fa2e3992. Restored 72d95f1365 keeps that verdict through executable/context equality.

Counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.

Exact next step: restore saved dependencies; implement native-equivalent induction transport using k+remaining=N and nonwrapping 0<=k<=N<=0xffffffff, preserving N's full interval and NZCV. Generate post-JJoagQ only, compare against retained B, and claim/load each changed B once.

Blocker for interval narrowing: the native substring argument has no proven upper bound smaller than 0xffffffff. Existing full-width scalar transport preserves that interval. The measured endpoint is instruction evidence, not a new accepted candidate.

Worktree saved/dropped: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe311-20261207T105533Z. No background jobs. Receipt kprog/results/verify-tasks/atetframe311/README.md; raw evidence /workspaces/kprog-raw/atetframe311/.

Upstream provenance: process_call_heap lookup P0x30 -> X20; address offset mask P0x148; header u32 at X20+masked_offset+0x94. The address mask supplies no numeric bound on that header.

Receipt commit: 046cc328b4444a9321fd9135834600197bc6aeb9 Record native substring-length interval and full-width scalar transport (7 receipt/evidence files, 313 inserted lines; zero production lines).
