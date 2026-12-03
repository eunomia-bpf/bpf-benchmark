# Tetragon advancing-pointer bounds in native P

Session xfacomplex8, 2026-12-03. Both requests meet this task's P-side disposition: the advancing data-pointer dereferences are bounded by a mutable u32 length, with no relation bounding that length by the remaining map value. This completes the native-bound diagnosis requested in prompt.md.

| Request | Accepted before | Accepted after | Retained refusal | Last B index | Processed instructions |
|---|---:|---:|---|---:|---:|
| post-0s9h2j | 0 | 0 | instruction-analysis limit | 13433 | 16777217 |
| post-5K7kE9 | 0 | 0 | instruction-analysis limit | 13402 | 16777217 |

These are the retained candidate3 loads from xfacomplex6/verdicts16g. This session generated zero B, performed zero loads and made zero production changes. Tetragon named requests remain 0/2 accepted. The predecessor's retained application baseline is 35 accepted Tetragon requests; this session supplies no application census. BCC, Cilium, Katran, Tracee and OTel have no new counts.

## Bounds of the actual native addresses

Let M be the process_call_he map-value base (25632 bytes), m the native masked offset, o the payload offset argument, k the RCX scan counter, j the RSI matching position and L the zero-extended u32 length copied into RBP. The native instructions give:

- m is in [0,2047]. The pointer before the filter call is M + 0x90 + m.
- o is 4 or 8. The length load reads u32 at M + 0x90 + m + o - 4; the data pointer starts at M + 0x90 + m + o.
- Each scan initializes RCX=0 and RDX=data_start; its increment advances both by one. At each data read the address is M + 0x90 + m + o + k + j.
- The unsigned comparison before each read establishes k+j < L. The increment's equality exit preserves k < L on the nonzero-length scanning path.
- The case-insensitive path has j in [0,99] at its data read. The case-sensitive path checks j <= 98 before its data read. A mismatch can advance k with j=0 on every scan step. The 100-candidate bound controls another loop.

For a one-byte read, the required object bound is 0x90 + m + o + k + j < 25632. Neither k+j < L nor either constant bound on j establishes this relation for a full u32 L. The mask is applied once to the starting offset; no mask, clamp or map-end comparison is applied to the advancing pointer or scan position. The dispatch between the u32 load and the scanner call tests a separate filter field and carries EDX unchanged. The nonzero-length test removes L=0 and adds no upper bound. Thus the source-side range information available on this path does not include the required object bound.

| Native fact | post-0s9h2j | post-5K7kE9 |
|---|---|---|
| m mask and base +0x90 | 0x168; 0x16d/0x171 | 0x1c0; 0x1c5/0x1c9 |
| o=4 and branch to shared call | 0x2a2/0x2a7 -> 0x31a | 0x2fa/0x2ff -> 0x372 |
| o=8 and shared call | 0x315/0x31a | 0x36d/0x372 |
| u32 length load; payload advance | 0x9ca; 0x9ce/0x9d0 | 0xa26; 0xa2a/0xa2c |
| scanner call; length copy | 0xa37; 0x168b | 0xa93; 0x16e7 |
| nonzero-length gate | 0x1695/0x1697 | 0x16f1/0x16f3 |
| case-insensitive counter/pointer increment | 0x16cf/0x16d2 | 0x172b/0x172e |
| case-insensitive equality exit | 0x16d5/0x16d8 | 0x1731/0x1734 |
| case-insensitive k+j < L test | 0x16e0/0x16e3 | 0x173c/0x173f |
| case-insensitive advancing-pointer read | 0x16ed: movsx r8d,BYTE PTR [rdx+rsi] | 0x1749: movsx r8d,BYTE PTR [rdx+rsi] |
| case-sensitive counter/pointer increment | 0x1796/0x1799 | 0x17f2/0x17f5 |
| case-sensitive k+j < L test | 0x17a7/0x17aa | 0x1803/0x1806 |
| case-sensitive j <= 98 test | 0x17b5/0x17b9 | 0x1811/0x1815 |
| case-sensitive advancing-pointer read | 0x17bf: cmp BYTE PTR [rdx+rsi],dil | 0x181b: cmp BYTE PTR [rdx+rsi],dil |

Both nonzero-length scanning branches are covered. The zero-length branches do map lookups rather than advancing-pointer data reads.

## Retained B state and provenance

At retained log line 97173 for post-0s9h2j, R9 has fixed offset 7834, m in [0,2047], k=7686, and L in [7687,0xffffffff]. At line 98706 for post-5K7kE9, those fields are 9571, [0,2047], 9423 and [9424,0xffffffff]. In both cases fixed_offset-k=148=0x94=0x90+4. These checkpoints therefore correspond to the o=4 input path. The predecessor's o=8 instruction examples do not cover that dispatch branch; both arguments enter the same native call context and share the missing length-to-object relation.

The retained checker verdict is analysis exhaustion: `BPF program is too large. Processed 16777217 insn`. The P-side disposition here is the missing map-value bound at the four native data-read instructions above. It is a static range diagnosis, distinct from an observed native out-of-object execution.

The retained candidate3 proof objects were parsed directly. Their hashes match xfacomplex7/native-evidence.json. diagnosis.json records native/proof/log hashes, selected checkpoint fields, per-request disposition and exact native read PCs. evidence.txt records the native instruction windows, checkpoint fields and 34-line refusal tails from the original logs. extract-evidence.py reproduces those records with --repo PATH --out PATH. Full native setup, dispatch and scan excerpts also remain under /workspaces/kprog-raw/xfacomplex8/.

Task worktree base: b24be55200774f3bfff704c79176df4ab20eba54. Retained load implementation of kprog/verify: c6db3ef927932077af2c9cbe7b9507c483d222f9. Retained generation implementation of kprog/verify: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Generation source: 36814bb768ecde6ea6aa2e63eb3e4a1ded8027de plus /workspaces/kprog-raw/xfacomplex4/candidate3.patch. Native P and the checker were unchanged.

## Disposition

Record both named requests P-side at the read PCs above and retain their checker refusals. This is the completion branch specified by the task when native dereferences are bounded only by the mutable u32 length. A convergent loop representation would still require the missing length-to-map relation for its data accesses. Adding that relation as a new runtime check or reducing the u32 length would change P's behavior.

Next coordinator step: retain both refusals in the existing census and close this scan-bound task for the frozen P. Start from this README.md and diagnosis.json when interpreting the two requests; evidence.txt contains the exact native instructions. Further progress on the absent P-side bound depends on a change to the frozen P contract or additional source-established range evidence. The current task makes no production transformation.
