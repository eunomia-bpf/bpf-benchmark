# x86 Tracee frame allocation

Named-request counts: Tracee post-LSEu4v is 0 accepted / 1 refused before and after. Other applications have zero generations and zero loads in this task; their totals remain with the coordinator census. Production changes landed: zero.

The xlsframe36 ordinary-binding candidate 9bb6b8d81d completed its first load: entry 640 bytes, rounded chain 672, refused at B94591 after 2241 processed instructions. Its worktree was saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe36-20261205T195702Z.

| Compiler representation | Entry bytes | Rounded chain bytes | Verdict |
| --- | ---: | ---: | --- |
| retained ordinary binding | 640 | 672 | refused |
| reuse | 520 | 576 | refused |
| rematerialization | 520 | 576 | refused |
| scalar map | 440 | 480 | refused |
| direct tag reloads local | 508 | 544 | refused |
| ordinary locals with copied tags local | 632 | 672 | refused |

Reuse and rematerialization each measured zero changed cells. bsame.py confirms both reproduce retained B bd9788c87856aade8f01aec0704eeb31427b08441a0c35458347b33e9b9b8227, so both retain the earlier refusal with zero loads.

The retained baseline MIR came from gen.py at candidate 319e44c1fe761d51f2c91a1fc41f5b74979a23fc. Reaching-definition separation identified 913 components in 29 spill cells, including 356 proven scalar components. Moving only those scalar components to private stack-map storage retained local pointer components and reduced the entry frame to 440 bytes. The first compilation used the arm64 stack declaration name; the corrected x86 declaration compiled without repeating analysis. The changed B was compared, claimed, loaded once and indexed as refused at B953 after 465 processed instructions. A map reload at B945 widens the tag; B948 selects tag 4 while the associated local value remains an event_data_map pointer. B953 then adds two pointers.

Keeping 176 direct byte-mask tag components local leaves 180 scalar map components. The entry frame is 508 bytes and the rounded chain is 544. Its changed B was loaded once and indexed as refused at B183863 after 8169 instructions. B183855 reloads an unbounded tag from the map at offset 544, B183856 copies it, B183857 masks it and B183859 selects tag 4. The direct-use matcher missed the intervening copy. The next candidate follows copies before a byte-mask use and starts from xlsframe36's ordinary-local MIR; it retained 252 tag components locally and mapped 289 scalar components. Its entry frame is 632 bytes with a 672-byte rounded chain, and its changed B was loaded once and indexed as refused. observations.json records its exact instruction evidence. All jobs completed, all three changed experimental B have indexed verdicts, and there are no pending claims.

These are compiler-intermediate experiments, with preserved B objects and source identities. No transformation is integrated into production. All new loads use kprog/verify at the commit recorded in observations.json, run outside the generation memory limit, stop on retained or busy index claims, and add each completed verdict. The kernel, checker, loader and P are unchanged. No timing was run.

The design sentence for production integration is design.md:464: corresponding observable accesses and control flow remain equivalent to P. The attempted storage transformations retain widths, move only scalar components and retain pointer components locally. The checker outcomes show that scalar tag identities also need local preservation.

Raw scripts, objects, comparisons, contexts, component inventories, compilation logs and checker logs are under /workspaces/kprog-raw/xlsframe37. observations.json keeps hashes and the short first-refusal instruction windows.
