# CMP interval preservation for the counted Tetragon loop

Application: x86 Tetragon, fourteen named requests sharing post-13aOPX B. Before: 0 accepted / 14 refused. Retained counts after this step: 0 accepted / 14 refused. No census ran.

The retained B at f6e83cc27aad56af119afc95aa21b10b79de53ca remains refused at B48221 after 15,838,065 processed instructions. This session reused that log and performed zero loads of that B. The eight-way candidate keeps its separately indexed processing-limit refusal.

P 0x16bc forms r15+16, and P 0x16c0 saves that pointer at rsp+216. The checker log retains its map-value representative in fp-240, offset 24352 in process_call_heap, and tag 6 in packed saved slot 27. P 0x1d30 writes a four-byte loop result at rsp+rbx+64. Native setup caps the iteration count to 1..4, sets rbx to zero and increments it by four; its store offsets are 64, 68, 72 and 76.

B40673 implements the equality exit. At index 4 it retains bound 5..12 with mask 0xc. At index 8 its unequal arm retains that interval. At index 12 its unequal arm narrows the bound to 8, and the analyzed index continues through 152. B49928 then clears saved slot 27, turning packed word 0x9999600000000000 into 0x9999000000000000. The later key load therefore becomes scalar at B48221. measured-cause.json and instruction-evidence.txt retain these instructions and states.

Candidate 6f3e980db25df5c4f0a711ddba4df5e1defb55a9 computes the unchanged CMP zero flag using ordered comparisons, retaining the first comparison's control dependence with the existing identity value barrier. Every input pair has the same equality result; all other flags retain their existing calculation. This follows design.md step 2: specialize faithful interpreter I to P and submit B to the stock checker. The added production hunk is six lines, plus its freeze evidence row. It restores the three earlier counted-fill commits in the task worktree.

Validation: 465,536 masked-subtraction equality cases passed across widths 8, 16, 32 and 64, including every 8-bit operand pair. The compiled BPF unit has two ordered comparisons. Raw check source, output and unit object are under /workspaces/kprog-raw/xtetlimit11/cmp-*.

Generation and a conditional first load run under /workspaces/kprog-raw/xtetlimit11/candidate12/. The generation process alone has a 6 GiB address-space limit. The driver compares against xtetlimit10 with bsame.py and stops for the same object or any claim other than newly reserved. Its guest runs outside the generation limit. source.json pins both source and verification commits to the candidate. The production candidate remains unlanded until the named requests gain.
