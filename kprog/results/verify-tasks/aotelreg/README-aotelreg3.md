# OTel function-layout diagnosis

Task base: 34732ff8e8. Inspected retained post-4PVpCs B from
candidate-aotelreg2, generated at d815781d6ce6bc5882a4b7d4bb56de33e2795c8d.
This step generated 0 B and made 0 stock-verifier loads.

The candidate contains 8808 entry instructions and an unreferenced 42-instruction
function in .text. Its ELF symbol table has two functions, and .BTF.ext has two
func_info records, one per executable section. There are zero local calls,
zero function-address instructions, and zero allocated-section relocations
referencing the extra function. All references to that function are debug/BTF
metadata. The extra function is arm64_sim_bpf_copy_scalar8, introduced as a
global noinline definition in 7781c68d58.

kprog/libnativeloader/src/native_loader_trusted.cpp:2620 assumes that every
other executable section holds a function the entry calls. It appends all
such sections and creates a function record for every placement at 2863-2884.
The candidate therefore submits two records for an entry whose call graph
contains one function. The stock count check in
vendor/linux-framework/kernel/bpf/verifier.c:19200 rejects that mismatch.
The retained refusal was "number of funcs in func_info doesn't match number
of subprogs", before instruction processing (0 processed, no B index).
The candidate ELF and .BTF.ext agree; the mismatch arises in loaded layout.

The earlier accepted candidate4 and refused control-base each contain two
ELF functions, two .BTF.ext function records, and 206 local calls. Their
additional function is called. elf-functions.json records numeric section,
function-offset, call-target, and relocation data without instruction dumps.
diagnosis.json includes the candidate hash and all extra-function references.

| Application | Retained accepted before | Retained accepted after | Total | New loads |
| --- | ---: | ---: | ---: | ---: |
| OTel | 5 | 5 | 6 | 0 |

The retained aotelidx membership is the application baseline; this step
creates no new census. post-4PVpCs remains refused. post-BxGDlf retains its
recorded accepted result. Verification utility commit:
7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes: 0.

Next: in a fresh task worktree, repair source-proof linking so the emitted
code and function records contain the entry's reachable subprogram closure,
including transitive calls. Start at relocate_trusted_proof in
kprog/libnativeloader/src/native_loader_trusted.cpp (executable-section
placement, call relocation, and function-record construction), together with
elf-functions.json and diagnosis.json here. Reuse the saved stack-address
candidate at /workspaces/kprog-raw/aotelreg/candidate-aotelreg2/applied.patch.
Generate a new post-4PVpCs B with the repaired source layout and load it once.
A verification-tool change also needs the existing fidelity controls.
Continue the stack-address diagnosis after this metadata refusal is resolved;
check all six OTel requests, including post-BxGDlf, before landing a gain.
