Step complete: diagnosed the retained post-4PVpCs function-record refusal.
Production changes: 0. New B: 0. New loads: 0.
OTel retained count: 5/6 -> 5/6; post-4PVpCs refused, post-BxGDlf accepted.
Exact cause: the candidate has an unreferenced 42-instruction global function; the source loader appends every executable section and submits 2 function records, while the stock checker discovers 1 subprogram. ELF and .BTF.ext both have 2 matching records.
This is an unresolved loader layout defect; no P-side cause is established.
Next: repair reachable-subprogram placement and matching records in kprog/libnativeloader/src/native_loader_trusted.cpp::relocate_trusted_proof; include the existing verification fidelity controls if changing the tool, generate a new B with candidate-aotelreg2/applied.patch, load once, then continue all-six OTel acceptance work.
Start evidence: /workspaces/kprog-raw/aotelreg/metadata-aotelreg3/{README.md,diagnosis.json,elf-functions.json,elf_records.py}; /workspaces/kprog-raw/aotelreg/candidate-aotelreg2/{applied.patch,identity.json}.
Receipt: kprog/results/verify-tasks/aotelreg/README-aotelreg3.md, diagnosis-aotelreg3.json, elf-functions-aotelreg3.json, result-aotelreg3.md.
