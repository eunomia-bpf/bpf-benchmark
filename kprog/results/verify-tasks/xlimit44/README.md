# xlimit44: stack-backed component capacity

Candidate 7afaa61ef0 extends component-remainder lowering to stack-backed capacities and restores 0f70d78377's native unsigned subtraction guards. Candidate 1c0811b8ed places captures after their native entry labels. Production change: +153/-25 lines; evidence-open rows: +3. The candidates are saved without landing.

Tracee post-g3rXmG: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generation and zero loads. B at 0f70d78377 remains recorded as refused at B133847 after 16,777,217 processed instructions. B at 1c0811b8ed was refused at B157981 after 18,524 processed instructions, with an unbounded R1 memory access. This maps to the fallback MOV_LOAD at native P0x31fd (BTF anchor B157676). Rounded stack chain: 480 B (448 + 32).

Generation succeeded under a generation-only 6 GB limit and emitted 14 component captures. bsame against xlimit43 reported different bytecode; claim returned 1, one load ran outside that limit, and add returned 0. The load used kprog/verify at 1c0811b8ed. No running jobs remain. The initial compilation was stopped before any load to correct capture entry labels; its logs remain in initial-generation/.

Each capture proves dominance, the same stack slot and identical reaching-store sets at both capacity reads, unchanged capacity and stack pointer between capture and update, and the copy bound equal to request minus one. Four negative matcher cases and 343 modular arithmetic triples passed. Raw artifacts are retained at /workspaces/kprog-raw/xlimit44/. Earlier verdicts remain with their bytecode.
