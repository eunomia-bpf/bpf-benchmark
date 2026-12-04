# Arm64 range and pointer continuation

The named cohort retains Tetragon 0/31 and Tracee 2/13 accepted. post-BCcnzN and post-j1Jnx6 keep their arange6 acceptances without generation or load. The other 40 requests retain their recorded verdicts.

Two candidate revisions produced four distinct B for post-DVhNxO and post-DtnFwf. Each was compared with bsame.py, claimed before its first load and durably added to the shared verdict index. B at d4242cf54f and B at 5062f372a3 were refused for the 16,777,217-instruction processing limit. Exact B indices and source instructions are in instruction-evidence.json and mapping.json. Each recorded refusal remains associated with its own B.

Pass 2 selects the direct scalar fill arm when native layout analysis proves a non-stack destination. The second revision groups complete 64-byte spans and retains exact word and byte remainders. The fill equivalence check passed 8,390,656 combinations (lengths 0..4096, destination offsets 0..7, byte values 0..255). No P-side semantic refusal was proved. The stock checker and P were unchanged.

Production candidates remain saved; no production change landed. source.json records candidate commits, generation source identities, verification-tool commit and loader hash. Raw objects and logs are under /workspaces/kprog-raw/arange14/. candidate.patch preserves the cumulative changes from 088a5fa7fd.
