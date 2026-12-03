# Helper memory argument diagnosis checkpoint

One completed diagnosis from the 13-request Tracee cohort in kprog/results/verify-census-x86/20261203T1140Z/ (receipt source 34201beeb3). The diagnostic worktree source was 7abe4729e982175b5371556b0655e9123a56a4f3. Production changes: 0 lines. New B generated: 0. New stock-verifier loads: 0. programs.tsv keeps every retained source identity. All 13 retained loads used verification source c6db3ef927932077af2c9cbe7b9507c483d222f9.

| Application and scope | Before accepted / requests | After accepted / requests | New loads |
|---|---:|---:|---:|
| Tracee, named cohort | 0/13 | 0/13 retained | 0 |
| Tracee, diagnosed post-d0uhYQ | 0/1 | 0/1 retained | 0 |

Application-wide counts remain the named census: Tracee 39 accepted, 126 refused, 2 load errors, 2 without P; 169 requests, 165 loaded. No application-wide census ran here.

## post-d0uhYQ: B-side type loss

Retained B4524 calls bpf_map_lookup_elem#1 and refuses R2 as scalar, processed 26924 instructions, stack depth 344. Retained B DWARF maps the call to generated C line 3752, matching P+0x109c. P+0x1090 loads RAX from [rsp+8], P+0x1095 forms RSI = RAX+20, P+0x1099 supplies the inner binary-filter map in RDI.

P+0x1db obtains a proc_info_map value; the non-null pointer reaches R14 and P+0x2ca stores it to [rsp+8]. B1354 writes the address into the simulated stack map; B1356 retains its typed representative at fp-40. B1360 sets the tag nibble to 6 (tag word 96).

P+0x2eb obtains a scratch_map value. P+0x304 sets size 200, P+0x309 supplies that map value in RDI, P+0x30e calls memset. B1390-B1395 fills those map bytes. B1400-B1403 then clears the unrelated [rsp+8] type: tag word 96 becomes 0, fp-40 becomes 0. The memset writes map-owned storage and leaves P's stack bytes intact.

The cause is kprog/formal/c/VerifierLoopShaping.h:157: X86_SIM_L_EXEC_CALL_MEM_STEP ends with X86_SIM_L_HELPER_CLOBBERS(). Its definition in kprog/x86/x86_sim_local_bpf.h:3887 clears every stack value fact. The loop already uses tagged destination stores. At P+0x724, B5896 reloads the still-present address from the simulated stack map, B5899 observes a zero tag, B5913 chooses scalar data. P+0x93c later spills that scalar; P+0x1090 reloads it for the refused key. This is a B-side type-preservation problem; P remains frozen.

Reconstructed C used the retained proof object and the task worktree renderer; the relevant line numbers match retained B DWARF. Native instructions and relocations came directly from the retained proof object. post-d0uhYQ-evidence.txt preserves the register chain. baseline-summaries.tsv and refusal-windows.txt cover all 13 refusals. Raw disassembly and scripts: /workspaces/kprog-raw/xhelparg3/.

The other 12 requests have helper, argument, B index and processed counts in programs.tsv; P-instruction mapping and classification remain pending. This checkpoint ends at the completed-diagnosis boundary with zero candidate generations or loads. No infrastructure blocker was observed.
