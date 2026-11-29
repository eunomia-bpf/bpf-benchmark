# Resume the same SP store to the original RETURN provider

resume takes the EXACT supplied SPStore. It executes143 original source
steps: SP-continuation exit, memory-offset setup/numeric operations, actual
R30 word/tag table reads, RETURN-valid check and the original kind3 call.
Every step keeps that store's after-heap. No new preindex result is chosen.
R30 RETURN10 and current valid0 are derived using real entry resources and
same-store frames. The actual linked callee receives the original uint3.

The provider is not executed, assumed to exist, return or preserve memory.
The first attempt used an unsupported reverse-unfolding simp modifier;
complete source/log/receipt are retained. The fix uses the original source
equation and two primitive transitions, with no statement or limit change.
