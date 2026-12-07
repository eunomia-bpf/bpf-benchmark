atetframe280: retained post-JJoagQ release-state analysis.

Retained B source: afe8051b814c3c89a57cf8d0b8e1ced37b1d074f (saved candidate).
Retained verification source: c65d03ba6587a59916d4e33853e8757c12664b10.
Prior receipt: atetframe278, 110a55d9273964d3e49edce0e3c3318d6a02e439.

The retained full-state capture contains 1,048,587 instruction records across 1,938 instruction indexes. The B7789..B8001 release region accounts for 208,009 records. B7821 has 886 captured visits. Updating the most recent explicit branch state with instruction annotations yields 886 distinct reconstructed snapshots at B7821. These are counts within the retained rotating capture, not counts for the complete checker run. The capture begins mid trace; reconstruction uses only recorded annotations.

R0 has the most recorded forms: 886 distinct map_value_or_null forms with fresh IDs, distributed over five map shapes after removing IDs. fp-192 has 181 forms, five after removing IDs; fp-344 has 119 forms, all still distinct after removing IDs; fp-264 has 62 forms, three after removing IDs. Removing IDs here is an analysis of text only. It does not establish equality of native pointer values or permission to change pointer provenance. release-states.json retains the forms and their frequencies. state-analysis.json retains instruction-visit counts and the direct store annotations.

Instruction evidence: B7821 is opcode 0x73, storing R1's low byte at R2+11. Its direct annotations are identical on all 886 visits: R1=scalar(), R2 is the simulator stack map value at offset 144. The nearest BTF location is B7789, generated C line 18703, ARM64_SIM_BPF_CALL_bpf_map_lookup_elem(), mapped by atetframe278 to P0x1900. The native P0x1904 tests X0 for zero; P0x1908 sets X1 from X19; P0x190c consumes X0 as the map argument of the next lookup. The source therefore needs the complete typed pointer through this release. The largest form count is not evidence that those concrete pointer values are equal. A scalar boolean replacement would change P's next helper argument.

The retained verdict remains: refused after 16,777,217 processed instructions, stack frame 416 bytes, stopping at B7821. Read-only vindex lookup returned the retained atetframe276 refusal. This session started no generation, claim, load or capture. No acceptance was regenerated or reloaded.

The saved afe8051b81 production paths were restored in the task worktree at current master 028f593d3e for source inspection. No new production transformation was selected: the captured forms do not yet identify an equal-native-value representation to canonicalize safely. No freeze exception was added. wt.sh drop saved the inspected candidate under /workspaces/kprog-raw/worktrees-saved/kprog-atetframe280-20261207T061929Z and removed the task worktree. No production change landed.

Named application counts before -> after:
BCC 0/0 -> 0/0
Cilium 0/0 -> 0/0
Katran 0/0 -> 0/0
OTel 0/0 -> 0/0
Tetragon 0/1 -> 0/1
Tracee 0/0 -> 0/0

Exact next step: Attribute fp-192 and fp-264 at this retained B's P0x1900 release to native scalar registers or packed metadata, using the retained object and its generated instruction mapping. Establish which equal native scalar values have different storage forms before choosing a canonicalization; preserve R0's typed pointer for P0x190c. Restore afe8051b81 in the next task worktree, make the identified lowering change, generate only post-JJoagQ, compare with the retained B, claim and load a different B once, and land only if the named request gains. This session records instruction evidence; implementation and the next changed-B verdict remain outstanding.

Background jobs: none. Workspace pod address: 10.42.1.20.
Blocker to a justified canonicalization: source attribution/equality of the varying scalar spill representations is not established by this capture analysis. The native pointer dependency is established and must be preserved.
Raw output and analysis scripts: /workspaces/kprog-raw/atetframe280/.
