# xframe79: initialization and liveness of observed frame halves

Candidate `a9707fb881` tracks low and high halves independently in the existing private frame allocator. Four-byte stores define and kill their written half; four-byte reads require and retain their observed half. Interference covers accesses to overlapping halves. A read lacking a reaching definition keeps its private cell, including cases with a missing high-half definition at a join. The standard checker and source programs remain unchanged.

All 46 focused tests pass: 14 allocation, 10 frame-lifetime, 14 comparison and eight packed-half tests. Six new allocation cases check disjoint low/high values, a live high half across a low store, partial definitions covering a full word, missing high-half initialization and branch joins. Exact scalar outputs are compared for the defined-value cases.

The xframe78 compiler-input diagnostic reports 131 eligible cells, 944 bytes and a 131-cell interference clique totaling 944 bytes before packing. Every observed read has a reaching half definition. Cell246 has 482 reads and cell264 has seven, with zero missing definitions for either cell. This diagnostic uses the xframe78 pre-packing machine input; its artifact and phase are distinct from the earlier packed frame measurement. `input-allocation-evidence.json` retains every cell and its first machine reference.

The predecessor packed intermediate was cleaned up. The focused driver rebuilds it from the xframe75 compiler input with shaping source `76e3eae542` read directly from git into memory. Reconstruction produced 201,149,794 bytes in 196.719 seconds. The four earlier half-lifetime proofs pass: cells334/321/318/316 remove 2/3/2/4 dead preserve reads and their entry stores. Focused packed allocation and layout measurement are in progress.

The xframe75 generation at `b1980958e81504e55c4bf1c086eefca77771e7e8` ended with a 7,200-second timeout, exit1, and no object comparison, frame measurement or checker load. Its record remains beside the preceding results. xframe77 and xframe78 generation remain active at this receipt.

Retained counts: Tetragon named0/33, application68/116; Tracee named0/19, application132/165. These counts are unchanged. Claims, loads, new verdicts and production landings remain zero. Full generation and executable comparison for the current candidate are in progress. `artifact-identity.json` names the candidate and verification tree.

Exact next step: consume the completed focused frame and clique report, then full generation and `bsame.py` comparison. Stop on executable equality; claim and load a changed program only when its rounded call chain is at most512 bytes. Retained and busy claims stop without a load. Record each first load with the indexed verdict. Land only after a named gain. Preserve the candidate and raw evidence if the chain remains above512.
