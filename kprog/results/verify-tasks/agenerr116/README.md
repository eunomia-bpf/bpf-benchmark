Arm64 Tetragon shared processing-limit measurement

Named requests: post-fSeJSO and post-pzCbRM. Their retained B at 465f9495fad3d0695068ef58c4e1bc99cd1cd365 remains refused at B38282/P0x36c4 after 16,777,217 processed instructions, stack 432 B. Verification source is c65d03ba6587a59916d4e33853e8757c12664b10. This receipt completes the task prompt's measured-cause endpoint. Production changes, generation runs, claims, ordinary loads and diagnostic loads: zero. No task worktree or background job was started.

Existing capture found: aframe178/post-zI4Shd, generated at 7f1174e557fec634688639460893bd22bb6fc3ac. Canonical comparison reports same for each named B and the captured B, digest 4e15acc9d5c85f48ab07a469ab531f21a5d95caaf6c1c668f7561398440fde4b. comparisons.tsv records both comparisons. Read-only index lookups retain both named refusals; index-lookups.json preserves the records. No new verdict is inferred from the diagnostic.

The diagnostic used the retained standard checker and a 16 GiB KVM guest. Its full rotating capture has 1,073,741,823 bytes, 659,163 captured instruction visits over 950 instruction indices, and the terminal processing-limit record. The recorded terminal statistics are max_states_per_insn=37, total_states=1293302, peak_states=2185, and stack depth 432. These measurements describe the retained captured segment.

The actual load contexts differ in request name and one map field: socktrack_map.max_entries is 32000 for both named requests and 1 for the diagnostic request. All other recorded context fields match. instruction-evidence.json retains these context differences, original B identities and the diagnostic identity. The diagnostic remains attached to its own load context.

Measured instruction evidence, mapped independently through each named B's embedded BTF and DWARF to its native proof:

- B38282 maps to P0x36c4, add w8, w8, #2. It is in the halfword-copy tail after P0x36bc/P0x36c0 and before the bit-test at P0x36c8. B38287 maps to P0x366c, add x29, x25, x29; its 56 complete captured records contain 28 normalized classes, R7 values 0..62, and R8 numeric values 8..64.
- B39427-B39431 each have 13,639 visits. Their BTF/DWARF regions are the byte-copy tail at P0x3784, ldrb w9, [x2, w8, uxtw], and P0x3788, strb w9, [x0, w8, uxtw]. B39428 adds the carried cursor to the stored base; B39430 stores the byte.
- B39483 maps to P0x37e4, ldrh w9, [x2, w8, uxtw]. Its 6,830 complete records have 2,054 normalized classes. R6 and R7 each have 1,023 numeric values, minimum 4 and maximum 4092; R2 has 1,023 coordinate forms; fp-312 has 512 interval forms.
- B39312 has 2,590 normalized classes and a zero BTF line. Its exact P operation remains unassigned.

This is measured copy-cursor and coordinate-state enumeration across the native copy tails. P0x36c4 is the original stopping region; the leading captured sites are later in the same native function. The evidence does not establish a sole cause or prove any varying field dead. Programs declined for genuine semantic reasons remain declined. A source-proved lowering reduction and its first changed-B verdicts remain outstanding.

Counts use aframe175's carried 349-request baseline. This measurement adds zero acceptances:

| Application | Before | After |
| --- | ---: | ---: |
| BCC | 23/23 | 23/23 |
| Cilium | 27/28 | 27/28 |
| Katran | 1/1 | 1/1 |
| OTel | 6/13 | 6/13 |
| Tetragon | 66/115 | 66/115 |
| Tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

collect.py reproduces the read-only comparisons, index lookups, source mappings and receipt evidence from retained inputs; it generates and loads no B. mapping.py contains the retained BTF/DWARF mapper. input-checksums.tsv pins the capture and analysis inputs. original-vlog.txt summarizes the indexed stopping verdict. Raw collection log and decoded native regions are under /workspaces/kprog-raw/agenerr116/; the compressed capture stays under /workspaces/kprog-raw/aframe178/post-zI4Shd/full-state.log.gz.

Exact next step: extend arange134's counted range-copy and coordinate-materialization work to both named requests and post-zI4Shd using the measured P0x36bc-P0x36c8 and P0x3784-P0x37e4 tails. Prove byte outcomes, overlap behavior and native live coordinates before changing lowering; preserve the one-helper layout and the 512 B combined frame bound. Implement in a fresh task worktree on current master with freeze-open evidence, then generate only still-refused named requests with generation-only 6 GiB limits. Compare each B with its retained B, claim it, load a reserved different B once in a 16 GiB guest, add the verdict and land on a named gain. The existing captured B receives zero further diagnostic or ordinary loads. Blockers for the measured-cause endpoint: none. Pending jobs, PIDs and expected finishes: none.
