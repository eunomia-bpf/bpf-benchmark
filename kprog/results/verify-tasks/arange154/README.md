# arange154: full-run instruction-counter diagnostic

The retained post-3JT6pR and post-7d0EC6 programs generated at fbeb27cf07 have identical executable bytecode according to bsame.py (357def9804c81e9ed2aa899f98f7fad8af98fd907b3ae441c459b0b772fb65f3). Both retain their arange152 processing-limit refusals at B15418 after 16,777,217 processed instructions. Static frames remain 504 B, rounded to 512 B.

One observation-only diagnostic for post-3JT6pR is submitted to spark1 as arange154-1.sh. It uses the arange146/arange151 processing-loop counter setup, the existing arange152-load/ws object and request, a 16 GiB guest and the retained kernel image. No generation, vindex claim, verdict update or production change occurred in this continuation. The diagnostic records a visit count for every B instruction, including zero counts, and validates sequence continuity and trace overruns. It preserves the indexed verdict.

The counter parser passed three synthetic inputs. All 10,431 generated-source BTF line records matched the retained source map; 248 rows refer to other source files, and no generated-source row mismatched. diagnostic-inputs.tar.gz retains the runner, counter sources, source map and analysis scripts. preceding-counter-groups.json retains the post-fSeJSO comparison reference at ffac362139: P0x16b4 had 4,955,334 visits and P0x1680 had 1,876,737. The new pair's leading groups remain pending collection.

The upload server PID 475132 serves port 19854 at the observed pod address 10.42.1.20. It launches analysis on collection; successful analysis checks and stops only this server. Local raw outputs remain under /workspaces/kprog-raw/arange154. The unmodified task worktree was saved and removed after setup. No production commit landed.

Counts before -> after: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6; arm64 census reference 263/349 -> 263/349; named requests 0/4 -> 0/4. result.md records the pending process paths and exact next step.
