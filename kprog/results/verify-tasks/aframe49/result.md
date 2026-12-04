# Exact next step

Start a new task worktree and restore the saved candidate chain from /workspaces/kprog-raw/worktrees-saved/kprog-aframe48-20261204T182256Z, or apply candidate.patch at an appropriate current base. The latest source is 864cc229af; its B is identical to 45b95e7691 and keeps the retained refusal without a load.

Continue at native P0x36e4, the bounded non-stack memset. The last changed B reaches the processing limit at B56549, generated source line 80397; the nearest native label is arm64_l_36e4 at line 80376. Start with kprog/verifier_range_shaping.h:390 (ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET), its 64-byte numeric groups, and kprog/verifier_shaping.py:1161 and :1722 (native non-stack and maximum facts and call emission). The refusing instruction is the numeric-iterator backedge, 'if r3 s> -1'; its current value is 4. exits-refusal-location.txt and exits-source-labels.json.gz in evidence.tar.gz retain the mapping. Determine which live auxiliary values remain distinct across that iterator and express the same fill with less per-iteration state while retaining every native store and exit.

The byte-copy exit relation work passed its differential checks and moved the recorded processing-limit location from B49053 at 8fbc949f38 through B54498 at f518e31a60 to B56549 at 45b95e7691. The bounded-fill alias-state edit at 864cc229af generated identical B. Load only a different B once after bsame.py and an authorized vindex claim. Active Tracee counts remain 0/1 accepted. Other applications have zero generations and loads here.

Generation and loads are complete; no generation PID remains. The Spark1 driver ended with status zero after its three completed batches, and its verification container is absent. No native-program semantic refusal is established.
