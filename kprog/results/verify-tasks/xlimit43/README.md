# xlimit43: checked capacity subtraction

Candidate 0f70d78377 at baseline 5393b3f0ca restores the saved copy representation and exposes each native register SUB32/JB pair as an unsigned operand comparison. Both edges execute the original subtraction, preserving its register result and outgoing flags. Production change: +64/-18 lines; evidence-open rows: +2. The candidate remains unlanded.

Tracee post-g3rXmG: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generation and zero loads. Generation succeeded under a process-local 6 GB limit. bsame reported different bytecode; vindex claim returned 1, one stock-checker load ran outside that limit, and add returned 0. The changed B was refused at B133847 after 16,777,217 processed instructions; the BTF source anchor starts at B133842, native P0x267d (add rdi,r15). Rounded stack chain: 480 B (448 + 32). Each earlier verdict remains with its own B.

Focused emission checks passed for SUB32/JB, incoming edges and alternate conditions; 49 unsigned boundary pairs passed. Generated source contains 18 direct unsigned guards, including P0x2b23, and zero component-remainder captures. Existing x86_component_remainders requires a callee-saved remaining-capacity register. This request reloads its remaining capacity from [rsp+8] into RAX before its SUB32/store updates, so that representation does not cover its stack-backed capacity chain. The explicit guard alone did not yield acceptance.

Raw artifacts: /workspaces/kprog-raw/xlimit43/ (candidate-state.json, source-evidence.json, refusal-mapping.json, guard-check.json, candidate-load-identity.json, generation and check logs). evidence.json records the bytecode digest and source identities. No running task jobs remain.
