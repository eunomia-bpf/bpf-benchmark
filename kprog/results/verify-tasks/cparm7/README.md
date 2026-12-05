# cparm7: retained arm64 Tracee state evidence

Named request: post-rLjXt6. Accepted/refused: 0/1 before, 0/1 after. The retained standard verdict belongs to source 1ca291c356fa27a2844004fca17f649d91081f98: 16,777,217 processed, B8892, P 0x2018; rounded call chain 448 bytes. This session generated no B, acquired no load claim, and performed no load.

The completed cparm6 diagnostic records 389,491 instruction visits across 2,857 instructions. B7593, B7595, B7596, B7597, B7598 and B7599 each have 5,219 visits. They map to P 0x2a3c, `ldr x0, [sp, #88]`, generated source line 32138. B7596 stores the map-backed scalar into fp-184; the retained 80 examples for R1 and fp-184 differ in scalar identity. B7597 loads 0xcc006bbbb66b6610, B7598 shifts it by 44, and B7599 extracts tag 6. The source enables pointer binding M(11,8) at that load. These examples locate repeated processing and identify the differing fields; they do not establish numeric interval differences or a causal reduction.

Structured evidence is in measured-cause.json. Full retained analysis: /workspaces/kprog-raw/cparm6/{analysis-summary.json,histogram.json,source-map.json,generated-source.c.gz}. The diagnostic stays alongside the indexed standard verdict.

The task worktree was created at ae818ff6af. During source inspection the transport reported a container task failure; the subsequent Workspace had no /usr/bin/python3 and no /var/tmp/kprog-worktrees/kprog-cparm7. PVC evidence survived. No production file had been edited, and no task job was started. See result.md for the continuation.
