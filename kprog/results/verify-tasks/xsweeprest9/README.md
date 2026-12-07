xsweeprest9: post-MtIuQx frame measurement and native spill identities

Tracee named cohort: 0/3 -> 0/3 retained acceptances. post-MtIuQx,
post-NJvQpp and post-cFmuAG each remain 0/1. No production change landed.

The completed xsweeprest8 generation used candidate 906ebb3f08c99031cfd87e6079ad42990fd9b5b6
(Reconstruct private word identities from unchanged frame roots). Its executable
B is the same as B at 64fe9a129d according to bsame.py:
7077097ed71d6e776a245ef9d0520442362d5c8c0b36662ae5e6c5ac42a6f322.
Frame choices are [624,0], [536,0] and selected [544,0] bytes. The selected
rounded call chain remains 544 bytes, 32 bytes above 512. State: layout-exceeded.
Zero claims, zero loads and no checker log; processed count and refusal instruction
index are absent. post-NJvQpp and post-cFmuAG were neither generated nor loaded
because the post-MtIuQx candidate has no acceptance.

Instruction evidence from the generated MIR at 906ebb3f08:

- Slot 662 has 121 stores and 97 reloads. It holds several reaching lifetimes.
  The helper result at bb.15:21, native call 0x273, is stored at bb.15:76 and
  reaches five reloads. Native 0x278 copies RAX into RBX; RAX changes at 0x286.
  Reloads bb.25:8 and bb.26:8 map to native 0x315 (mov [rbx+8],rax) and
  0x33c (mov byte [rbx+0xb1],al). Native RBX keeps the value over this range;
  generated B holds its full-width pointer snapshot in the cell. The other
  three reloads in this lifetime have no direct native instruction mapping.
  The physical cell also holds constants, arithmetic values and other snapshots,
  so treating the whole cell as one fixed native register loses those distinctions.
- Slot 682 has two stores and 42 reloads. Its first lifetime starts at bb.0:64,
  from the original entry-stack-address input at bb.0:62, and reaches 41 reloads.
  For example, bb.69:3 feeds the numeric stack-base addition at bb.69:4, mapped to
  native 0x58b (and r14,[rsp+0x130]). The native prologue keeps current RSP at
  entry RSP minus 360 bytes (six pushes plus sub 0x138). It has no separate
  register containing the entry base. B keeps arena offsets and the numeric
  entry base separately. A repeated input read would change the saved identity.
  A later lifetime at bb.21730:3 reaches only bb.37421:12; its incoming physical
  R7 has 16 reaching definitions, retained in the evidence with missing locations
  recorded as absent. The second lifetime is not the entry-stack base.

The measured cause is retained pointer and numeric-stack snapshots rather than
an additional word-identity reconstruction exposed by candidate 906ebb3f08.
The unchanged B and 544-byte chain are recorded without a checker verdict.
The predecessor worktree was saved and dropped through wt.sh at 20:36 UTC;
its commit and patch remain under
/workspaces/kprog-raw/worktrees-saved/kprog-xsweeprest8-20261207T203615Z.

Evidence: summary.json, predecessor-candidate-result.json, frame choices,
request.tsv, instruction-evidence.json.gz and proof-disassembly.txt.gz. MIR
instruction records include reaching stores, register definitions and available
native source mappings; adjacent mappings are explicitly separate. The proof
disassembly is from the retained trusted_x86.proof.o, the P used for generation.
Raw files and logs remain in /workspaces/kprog-raw/xsweeprest9/ and xsweeprest8/.
No production source changed, so no additional tests were run.

Exact next step: inspect slot 683 (206 reloads in the prior frame inventory)
by reaching lifetime and native register identity. Choose a reconstruction only
from a retained unchanged root, preserving native accesses, flags and order.
Generate post-MtIuQx in a new wt.sh task worktree, compare to the retained B at
906ebb3f08 using bsame.py's printed word, and load once only when B differs,
the rounded call chain fits 512 bytes and vindex claim reserves the key.
Generate post-NJvQpp and post-cFmuAG only after post-MtIuQx gains acceptance.

Background jobs: none. Blocker for a first load: the rounded call chain is 544 bytes.
