# aframe298: generated helper signature and frame evidence

Request: post-HZ4h1r (arm64_qemu_corpus_19700101_000002_713901), Tracee.

The inherited generation at candidate 750f89385fe3fd9cc374fb48bd9efe30192f5964 completed with status generated. Its pipeline ended before comparison, claim or dispatch. The first assertion in aframe296/check_generated.py expected four helper parameters; the final LLVM function actually has one pointer parameter. Its BTF function prototype also has one pointer parameter, named arg1, and the BTF function name matches both the final LLVM function name and ELF symbol. The fallback debug name for the unnamed LLVM argument already agrees with the emitted BTF. No compiler metadata change was made.

The existing frame measurement reports caller 664 B and helper 56 B, giving a rounded call chain of 736 B (672 + 64), above the task's 512 B requirement. Inspection of the actual generated object finds a store at section kprobe/trusted instruction 2146, *(u64 *)(r10 -520) = r4; the deepest direct frame offset is -664. These are generated-object measurements, not a new checker refusal. The earlier 472/16 B frame measurements belong to the preceding B.

B at 2f5cb4d2f981fafbb2f731b7e842db5296b1622d remains refused at B1977 after 1,029 processed instructions, mapped to native P+0x8c, str xzr, [x8, #8]!, with R3 bitwise operator &= on pointer prohibited. B at 750f89385f has no checker verdict. bsame.py reports different executable sections, relocations and BTF. A read-only index lookup reports match=false. No new claim, generation, dispatch, load or collection was performed; the archive was never created. Application acceptances are unchanged.

| Application | Before | After |
|---|---:|---:|
| bcc | 23/23 | 23/23 |
| cilium | 28/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| Tracee | 140/169 | 140/169 |
| arm64 total | 264/349 | 264/349 |
| post-HZ4h1r | 0/1 | 0/1 |

Counts are carried forward from aframe296; no census was run.

The aframe296 worktree was saved and dropped at 2026-12-07T09:34:24Z, before its 10:55Z deadline. Its 33 candidate commits remain in the object store and in /workspaces/kprog-raw/worktrees-saved/kprog-aframe296-20261207T093424Z. candidate-commits.txt in the inherited receipt lists their order. No production commit landed. No transfer server or Spark job was started. Pipeline PID 1332915 has exited.

Exact next step: restore the saved 750f89385f candidate chain in a fresh task worktree. Inspect scalarizeFinalCapture in kprog/arm64/optimizer_region_impl.h and the final helper's aggregate capture in /var/tmp/kprog-tmp/aframe296/generated-final.bc. Determine why the final helper retains one aggregate-pointer input instead of the predecessor's four scalar inputs, and change the measured capture/liveness cause with native semantics preserved. Generate only post-HZ4h1r, measure a rounded chain at most 512 B, and check BTF against the actual final LLVM ABI rather than a fixed four-parameter expectation. Compare the changed B against the latest retained B, claim it, and dispatch its first stock-checker load when different and reserved. The inherited B has no verdict to reuse.

Blocker: generated frames exceed the task's 512 B chain requirement. A metadata-only parameter rename would leave this measured frame requirement unmet.

Evidence: generated-evidence.json records the final ABI, object identity and frame instruction evidence; inherited-new-frames.log preserves the complete measurement; inherited-pipeline.log preserves the stopped assertion. inspect_generated.py reproduces the focused object and metadata inspection without generating or loading B. Raw artifacts remain under /workspaces/kprog-raw/aframe296 and /workspaces/kprog-raw/aframe298.
