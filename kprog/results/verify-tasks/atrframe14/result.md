# atrframe14 completion

Completed the named producer/input-contract classification. Tracee post-LZV15h: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application-wide counts remain with the coordinator census.

Production commits: none. Production lines: 0. Test lines: 0. New generations, loads and captures: 0. Receipt files: README.md, result.md, source-evidence.json and native-consumer.txt. Inspected master: 77cf5f32eb38498732e3b1bea61a419912e621ab.

Measured instruction evidence: retained B5244/P0xa8c, processed 729206, comm size 16, map value size 200, pointer offset 52, remaining value bytes 148, native scan limit 4095. Retained B generating commit: 2cd528a990e0bd682dfe1f747d1593a8af11a749. Its existing verdict remains refused.

The producer helpers establish bounded strings for their own writes, including zero initialization, comm refreshes, full-context copy and parent-to-child task-info propagation. The independently checked tail reopens the map and has no terminating-byte input precondition in the request contract. This closes the task's alternative measured-cause endpoint. No concrete runtime reachability was asserted or tested.

Exact next step: retain this request's semantic-refusal classification in the coordinator census and advance to a different compiler-correctness problem. If a later task changes the actual input contract to carry an enforceable producer invariant, start with source-evidence.json's request_metadata/input_context, common/context.h:215-240, maps.h:60-68 and native-consumer.txt; establish that contract before deriving a shorter scan. The current inputs support no byte-preserving bound change.

Background PIDs: none. Task worktree: none created. Blocker to acceptance: P's independent tail-entry map-input contract supplies no string terminator invariant. No operational blocker. Source excerpts, metadata agreement and native instruction identities were checked; no implementation tests were needed for this evidence-only result.
