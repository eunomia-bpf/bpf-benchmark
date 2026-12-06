# Tetragon configured-predicate candidate verdict

Candidate `21c6bd440b956998cbc496a6c212bbba45f929ec`, following prerequisite
`dec93c1916`, generated post-JJoagQ successfully. Both candidate commits remain
unlanded. Comparison against atetframe79 returned
`different: btf rel .relkprobe/trusted sec kprobe/trusted`.
The new B SHA-256 is
`67b87dd5355c57d6aa30ea09b826c9b324490f23f3895db4f937e4400dca4641`.
It contains 713,390 instructions in kprobe/trusted and has a 512-byte static
frame. The checker reports a 504-byte stack on its explored paths.

The index returned claim exit 1 (reserved), and spark1 loaded this changed B
once. The stock checker refused B at candidate 21c6bd440b at its processing
limit: 16,777,217 processed instructions, limit 16,777,216. The last instruction
is B262946, a load from heap_ro_zero at offset 304. Its preceding address state
is map_value, value size 16,384, fixed offset 304. It maps to P0x1a04,
`ldr x11, [x20, x10]`, in filter_char_buf_equal's copy loop. BTF source line
18692 gives that load; source line 18738 branches back to arm64_l_1a04. The
native proof's load/store/advance/comparison sequence confirms the mapping.
The log reports max_states_per_insn 1,407, total_states 288,796 and peak_states
17,307. instruction-evidence.json preserves the BTF and native mapping.

The result archive passed input-archive, Image, verify-b and result-file
SHA-256 checks. The Image identity is the candidate contract's
`0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`.
Verification source is `c65d03ba6587a59916d4e33853e8757c12664b10`; the packaged
guest script matches the candidate's script byte for byte. vindex add durably
recorded the refusal and released the claim; load-results.json retains its
record. The log and guest identities are included here.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | overlapping retained frame group | 0/16 | 0/16 |

Earlier B at `5d8324c98e049a00ae456673f9b3b2c090f46cec` remains refused at
B33804 after 702,715 processed instructions, frame 504 bytes. The new refusal
belongs to the new B at 21c6bd440b. Other applications and the other fourteen
requests are untouched. There were zero production edits, zero worktrees,
one comparison read, one claim, one first load and one indexed verdict.
The named request gained no acceptance, so the candidate was not landed.

Next: run one permitted processing-limit diagnostic for this indexed B using
agenerr21's arm64 rotating-state capture, and histogram states by B instruction
before choosing a lowering change. Start from P0x1a04's source copy loop and
its measured state distribution; the instruction at the limit does not by
itself establish which instruction contributes the most states. Preserve the
candidate stack (dec93c1916 then 21c6bd440b) for that continuation. A changed B
gets its own comparison and claim; this B keeps its recorded refusal. The
remaining fourteen requests follow only after post-JJoagQ gains and the
candidate lands. No background job remains for this task. Raw output remains
under /workspaces/kprog-raw/atetframe83/.
