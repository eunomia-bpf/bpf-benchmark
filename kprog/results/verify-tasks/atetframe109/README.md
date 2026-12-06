Arm64 Tetragon post-JJoagQ verdict follow-up, 2026-12-06.

The completed atetframe108 finalizer recorded refusal and saved/dropped its candidate. f080b97745 is absent from master and origin/master. Its canonical B/context index key has one retained load and returns refused. This task performed zero generations, zero claims and zero loads. No production change landed, and no task worktree was needed.

At B874, the candidate is refused after 3,700 processed instructions with reached stack 408 bytes. Its deepest direct frame access is -412. BTF generated line 1309 maps this operation to native P0x140, `add x8, x20, x8, lsl #3`. The native sequence loads w8 at P0x128 and branches away for values above 4 at P0x130, so the scaled scalar index is 0..32. The neighboring generated/native operations distinguish this location from the matching ADD at P0x2a0.

B87281 stores map-value tag 6 to fp-308. After adjacent u32 storage, B868 reloads an unrestricted 0..4294967295 interval. B870 masks its low byte, and B871 admits stack tag 4. B872 reloads an unbounded scalar from fp-168; B873 reloads the process_call_heap map value from fp-272; B874 adds them and is refused. The offset spill was initialized with an unrestricted scalar at B39. instruction-evidence.json, tag-spill-evidence.json and offset-spill-evidence.json retain the exact instruction evidence.

The prior B at 03c2eab4ed retains its B97079 refusal (1,852 processed); the candidate B at f080b97745 retains its B874 refusal (3,700 processed). Each verdict stays with its B and source commit. The checker commit used for the candidate is c65d03ba6587a59916d4e33853e8757c12664b10.

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-JJoagQ | 0/1 | 0/1 |
| BCC, Cilium, Katran, OTel, Tracee | 0 named requests each | 0 named requests each |

The other fourteen frame-group requests retain their verdicts. Their generation step depends on a gained post-JJoagQ candidate landing. These counts describe this task scope; application census totals are unchanged.

Next step: restore the saved chain ending f080b97745 in a task worktree and extend proven lookup-tag retention to the native ALU operand at P0x140. Preserve its native arithmetic and helper arguments. Run focused tag/provenance tests, generate only post-JJoagQ, compare against the retained f080b97745 B with bsame.py, and load only a changed B under a new reserved index claim. The same tag-loss observation is shared with atetframe107, whose post-BZEDvA result identifies discriminator precision loss at the tail-call conversion.

Blocker: the named candidate remains refused at the measured scalar/tag conversion; no production landing occurred. No background jobs remain for this task. Raw evidence: /workspaces/kprog-raw/atetframe109/. Prior raw generation/load: /workspaces/kprog-raw/atetframe108/.
