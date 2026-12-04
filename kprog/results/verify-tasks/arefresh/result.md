# Refresh result

Pinned source: 06578a7a1207397185d43eee80da6017b4dc69fd.

Finished generation and loading: 0 new acceptances, 32 refusals, 16 generation errors. Every changed B with a load has one durable verdict. Retained acceptances were generated and loaded zero times. No production change landed. Worktree arefresh was dropped after generation and collection completed.

Exact next step: read programs.tsv and first-refusal-groups.tsv. Assign the generation errors to a new compiler task, starting from kprog/verifier_shaping.py frame_allocation and the recorded generation.log files inside evidence.tar.gz and the generation records under /workspaces/kprog-raw/arefresh/gen/. llc-18 reported a duplicate local value definition in the ordered MIR for post-7Jk1zZ and post-BZEDvA. The remaining refusal groups can be resumed as separate named compiler tasks from their recorded B and logs. Preserve each B's existing verdict.

Generation errors: arm64_qemu_corpus_19700101_000003_665543-post-7Jk1zZ, arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA, arm64_qemu_corpus_19700101_000003_665543-post-HE6rjy, arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ, arm64_qemu_corpus_19700101_000003_665543-post-Jh04m2, arm64_qemu_corpus_19700101_000003_665543-post-RfB57S, arm64_qemu_corpus_19700101_000003_665543-post-N5wXKA, arm64_qemu_corpus_19700101_000003_665543-post-TQL3Oj, arm64_qemu_corpus_19700101_000003_665543-post-X2sfqM, arm64_qemu_corpus_19700101_000003_665543-post-ZNotq8, arm64_qemu_corpus_19700101_000003_665543-post-dB6QVx, arm64_qemu_corpus_19700101_000003_665543-post-jOBI7f, arm64_qemu_corpus_19700101_000003_665543-post-l3ObNt, arm64_qemu_corpus_19700101_000003_665543-post-vMzTvN, arm64_qemu_corpus_19700101_000003_665543-post-vQ5kS4, arm64_qemu_corpus_19700101_000003_665543-post-z2sCGR.

Background generation/load PIDs: none. Raw records, input archives, results and script logs remain under /workspaces/kprog-raw/arefresh/.
