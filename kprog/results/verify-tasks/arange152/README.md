# Copy-tail liveness and diagnostic collection

Collected the existing arange151 diagnostic without a new load. Candidate ffac362139 post-fSeJSO was refused at B60562 after 16,777,217 processed instructions, with a 472-byte frame. The counter archive contains 69,038 instruction counters, 7,196 visited instructions and zero sequence gaps. P0x16b4 contributes 4,955,334 visits; P0x1680 contributes 1,876,737. The predecessor collection server exited after successful collection.

Candidate 26279d88d5 plus fbeb27cf07 removes seven source temporaries from the P0xb tail: saved_q, saved_tag, raw, pointer, tag, source and read_cursor. Architectural X25/X2 reads occur at their original use sites. The residual and destination cursor remain. Dynamic tag updates write only their selected fixed-offset word. The predecessor did not retain physical spill-slot metadata; the removed declarations are recorded as source objects, without assigning byte counts to them.

The candidate passes 98,304 packed-tag cases, 32,228 bounded tail-address traces and 860,160 ordered residual-tail traces across the four named requests. Generation is limited to three workers, each under 6 GiB, on CPUs 8–19. No performance measurement runs.

Generation and per-B comparisons are in progress. The first completed post-fSeJSO B differs from arange150 but matches an indexed refusal from arange147; its frame is 472 bytes, rounded to 480. This retained B receives no new load. The remaining generated objects will be compared and claimed before any first load.

Counts before -> retained after: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6; arm64 census reference 263/349 -> 263/349. No production change has landed.
