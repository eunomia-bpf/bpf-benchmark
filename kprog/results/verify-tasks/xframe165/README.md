xframe165: measured state variation after native RDI lifetime lowering

B at ff1588f7e232fe40690d056c4f926d21a91fa17b for post-0s9h2j
keeps its indexed refusal: 16,777,217 processed, first refusal B331569,
448+0 frame bytes, rounded chain 448 bytes. Its predecessor B at
30582e4bc4 keeps its refusal. The completed predecessor pipeline compared
the changed B, reserved it, loaded it once, and added the refusal.
Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

This task ran one permitted diagnostic for that refused B. The diagnostic
completed with exit 0; full-state terminal counters match its recorded
processing limit and frame. Its probe has no read failures or out-of-range
indices. The diagnostic has no new indexed verdict. The shared guest
reader SHA256 matches the first load. All raw logs remain under
/workspaces/kprog-raw/xframe165/; full-state.log is compressed.

Compared with xframe161, enclosing-loop B543 maps to B573 at P0x116:
header visits 5 -> 5; body visits 16,687,008 -> 16,688,448.
Source line 5797 maps to line 5871 at P0x1577:
attributed visits 2,417,010 -> 1,695,408;
B329160/B329161 map to B331592/B331593, each 142,282 -> 168,452 visits.
At B331592 there are 8,238 reconstructed incoming observations.
The most identity-independent forms are fp-360 67, R4 65, fp-272 64,
R9 36, fp-320 32 and fp-416 32. B573 has no retained incoming annotations.

The selected next location is fp-360. A conservative reverse CFG walk
finds ten reaching full frame stores and 25 call sites before those stores.
Source annotations include RSI updates and map-lookup call regions.
These definitions do not establish native deadness; the slot-to-native
live-value relationship is the remaining proof obligation. No speculative
lowering change was made. The measured-cause step is complete.

Counts before -> after (supplied snapshot, no census or other requests):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

No production change landed. xframe163 was saved and dropped at 02:54:19Z;
its commits 8f588a99b1, f57e623443 and ff1588f7e2 remain in the object store
and /workspaces/kprog-raw/worktrees-saved/kprog-xframe163-20261207T025419Z.
The empty xframe165 worktree was dropped. No background job remains.

Exact next step: recover those three candidate commits in a fresh task
worktree, regenerate only the compiler intermediates needed to map fp-360
at B331592 to native values, and prove each live byte and interval across
P0x1574..0x1585 and the recorded call sites. Change only a proven unread
value or a proven equal-value representation. Preserve P semantics and
the <=512-byte rounded chain. Then generate the refused named requests,
compare B with bsame.py, claim, load each changed reserved B once, add its
verdict and land only on a named gain. Retained verdicts need no reload.
