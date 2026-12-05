# post-LSEu4v tag-storage measurements

The Tracee named-request cohort remains 0 accepted / 1 refused before and after. Three experimental objects generated in xlsframe38 each have a retained indexed refusal. xlsframe39 recovered their completed outputs, recorded their instruction evidence, and performed zero generations and zero loads. Production changes and landings: zero.

| Variant | Entry frame, bytes | Rounded chain, bytes | First refusal | Processed instructions |
|---|---:|---:|---:|---:|
| Local tags, 48 narrowed cells | 508 | 544 | B185127 | 8720 |
| Separate byte tags | 446 | 480 | B956 | 467 |
| Seven byte cells packed into one word | 464 | 512 | B74016 | 2542 |

Request: `x86_kvm_corpus_20261201_143829_608812-post-LSEu4v`. Each comparison reported different B, each claim reserved its key (exit 1), and each indexed addition recorded refused (exit 0). No claims remain pending for these three loads. Their objects and logs remain under `/workspaces/kprog-raw/xlsframe38`, with `payload-tags` and `packed-tags` subdirectories. `observations.json` records object hashes, verdict keys, timestamps, checker logs and exact frame measurements. The static frame measurement and the checker's reached-path stack depth are separate measurements.

The first variant retains 194 tag-related components locally, narrows 48 cells, and maps 162 scalar components. At B185119 a byte reload has interval 0..255; B185123 can select tag 4 while the payload at B185121 remains typed as an event_data_map pointer. The chain also exceeds 512 bytes.

The separate-tag variant maps all 356 scalar components and adds byte copies for 176 tag cells. It reaches B956 with the same incompatible pointer operation. The packed variant colors these byte copies into seven cells and stores them in one local word, using two scratch cells. It meets the measured 512-byte rounded chain. Its failing tag is still read from the scalar map at B73999, with interval 0..0xffffffff; B74009 masks it to 0..255. B74011 selects tag 4 while B74010/B74015 retain an event_data_map pointer, producing the refusal at B74016. Thus this packing experiment does not cover every required tag reload. This evidence does not establish that packing all required tags would be accepted.

These candidates transform retained MIR from source commit `319e44c1fe761d51f2c91a1fc41f5b74979a23fc`, rather than a fully integrated gen.py change. The transformation implementation and load driver were taken from task source `b68d50e0c6f087561735bcef4e768ee779442424`; each load records that verification-tool commit. Scripts, provenance and final MIR archives remain in the raw directory. The initial packed compilation exited -6; its recorded corrected compilation exited 0 and produced the indexed object.

Exact next step: trace the scalar-map tag load at packed B73999 to its MIR spill component and extend the tag-use dataflow through that path; preserve its full scalar payload separately. Compute the frame and the reaching-store relationship for all tag reads before selecting storage. If this gives a faithful layout at or below 512 bytes, integrate it into frame_allocation, open the affected frozen path with this evidence, generate with gen.py, compare with the latest retained B, and claim/load only a different B once. Keep these three refusals with their objects.

The clean xlsframe38 task worktree was saved and dropped at 2026-12-05T20:38:22Z. Final MIR archives are retained; five rebuildable MIR scratch files were removed. No background jobs remain. The remaining blocker is tag/payload type correlation in compiler-private storage. Whole-application counts belong to the census.
