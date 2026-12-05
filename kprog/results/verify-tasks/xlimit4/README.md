# Tracee processing-limit lowering candidates

Tracee named cohort: 0/2 accepted and 2/2 refused before; 0/2 accepted and 2/2 refused after.

| Candidate | Request | Source | Verdict | Stop | Processed | Frame |
| --- | --- | --- | --- | --- | --- | --- |
| tail-merging disabled | post-LSEu4v | 158e6f00f9 | refused | B232629 | 16777217 | 512 B |
| tail-merging disabled | post-g3rXmG | 158e6f00f9 | refused | B142708 | 16777217 | 424 B |
| direct sign branches | post-LSEu4v | 17baca129a | refused | B226348 | 16777217 | 512 B |
| direct sign branches | post-g3rXmG | 17baca129a | refused | B152936 | 16777217 | 416 B |

Both candidates generated each named request, retained one ELF FUNC symbol per B, compared different with the immediately preceding retained B using executable comparison, obtained an index claim with exit 1, loaded each changed B once, and recorded each verdict with index-add exit 0. Every generated source-start and source-end commit agrees. Loader identities and raw logs remain beside each run under /workspaces/kprog-raw/xlimit4/. The verification-source commits are the source commits in the table.

Candidate 158e6f00f9 restores the saved numeric-copy candidates and disables machine tail merging during x86 B generation. Candidate 17baca129a removes that option and directly lowers adjacent same-lane TEST plus JS/JNS using the unchanged signed register lane. TEST remains present with its full flag effects. A branch with an alternate entry retains the original lowering. Focused checks cover 747 matched Tracee prctl branches and 255 binprm branches, including incoming-edge exclusion for every match. The final candidate production delta is +104/-9 lines; freeze records add four lines. The design sentence is design.md:134: specialize the faithful interpreter to P, compile the resulting C to B, and submit B to the stock verifier.

Instruction mapping corrects the predecessor's cycle interpretation. At source 93cf8a6b7e, post-g3rXmG B143734 maps to native TEST RCX at 0x2a76; the backward edge B143771 to B143729 is a layout edge. Both that stopping instruction and post-LSEu4v B225952, at native stack load 0x3472, belong to one-instruction strongly connected components. Their native regions are acyclic as well.

At candidate 158e6f00f9, post-LSEu4v stops inside the 29-instruction component B232624..B232653. It is the numeric byte-copy iterator, called from generated line 27904 and corresponding to native loop 0x6f71..0x6f8d: read one byte with recovery, store it, and stop at the RCX extent or a zero byte. The source pathname builder has 20 unrolled component iterations at vendor/bpf/tracee/pkg/ebpf/c/common/filesystem.h:223 and consts.h:29. At candidate 17baca129a the stopping instructions again have one-instruction components: post-LSEu4v B226348 is the native signed branch at 0x3470; post-g3rXmG B152936 is the R12 load from RSP+24 at generated line 11099. A stopping location alone does not isolate the upstream source of cumulative checker state growth.

Neither candidate gained acceptance, so neither landed. Both commits and their patch are saved under /workspaces/kprog-raw/worktrees-saved/kprog-xlimit4-20261205T065846Z; the net patch is /workspaces/kprog-raw/xlimit4/candidate.patch. Earlier verdicts remain with their B and source. Generation and loading finished, all four verdict claims were added, the worktree was dropped, and compiler intermediates were removed.
