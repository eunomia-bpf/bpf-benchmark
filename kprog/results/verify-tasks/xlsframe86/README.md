# Integer input spill layout

Candidate e9cb255977ad62b8d76bf98b9105419dc458d613: preserve integer input types during private spill layout; restored 0958163687 as f0f5472c76, then committed integer type propagation as d866422b04, equal-root reconstruction as 4da7168aef, and observable-access preservation as e9cb255977.
Tracee post-LSEu4v named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application totals belong to the census.
Outcome: changed B refused; one load; indexed. Fresh verdict: refused. Production landed: False. Error: none.
Retained B at 0958163687 refused at B3, processed 4, stack write -528; rounded chain 576 bytes. B3 initializes the generated entry frame before P begins and has no individual P instruction. The previous xlsframe85 pipeline completed and its verdict was summarized without a repeated claim or load.
Measured change: recognize the declared integer input only through its direct address or a local copy; retain every volatile read and all 64 value bits; clear address provenance at definitions, calls and block boundaries. Slot 1292 has one such store and 2094 reloads in retained pre-color MIR. Slot 1291 stores the entry argument. Slot 1325 stores a reload of slot 1315 plus 32138. Both predecessors provide the same root, and no root write reaches any of its 469 reloads. The candidate joins matching root expressions with explicit traversal and retains root-write checks.
Checks: 14 frame-root traversal cases and 15 numeric spill propagation cases pass; a separate missing-declaration case stays unproved. Baseline retained-input layout: 7 full scalar components, 399 cells, 44 colors, 352 bytes. These are offline measurements, distinct from a fresh B frame.
Candidate offline measurement: {
  "input": "retained xlsframe79 pre-layout MIR; offline allocation estimate, not new generated B frame size",
  "source": "0f1b358e2d",
  "request": "post-LSEu4v",
  "layout": [
    {
      "document": 1,
      "components": 482,
      "scalar_components": 102,
      "full_scalar_components": 8,
      "numeric_proof_iterations": 2,
      "discriminator_components": 104,
      "accesses": 15425,
      "scratch": 1290
    },
    {
      "document": 2,
      "components": 1,
      "scalar_components": 1,
      "full_scalar_components": 0,
      "numeric_proof_iterations": 1,
      "discriminator_components": 0,
      "accesses": 3,
      "scratch": 3
    }
  ],
  "allocation": [
    {
      "cells": 398,
      "edges": 13065,
      "degree_bytes": 344,
      "saturation_bytes": 344,
      "selected_bytes": 344,
      "degree_colors": 43,
      "selected_colors": 43,
      "document": 2,
      "reused_cells": 0
    }
  ],
  "evaluated_source": "d866422b04"
}.
Earlier equal-root offline measurement at 4da7168aef: {
  "source": "4da7168aef8ce489869c9d055e9108ef3d7c5e93",
  "input": "/var/tmp/kprog-tmp/xlsframe86/candidate-measurement/pre-color-1.mir",
  "reconstructed_snapshots": [
    {
      "slot": 1324,
      "root": 1314,
      "offset": 32138,
      "bits": 64
    },
    {
      "slot": 1663,
      "root": 1659,
      "offset": 2904,
      "bits": 64
    }
  ],
  "allocation": {
    "cells": 396,
    "colors": 42,
    "selected_bytes": 336
  }
}. Fresh B frame: {"object": "/workspaces/kprog-raw/xlsframe86/gen-v3/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o", "frames": {".text": {"bytes": 9, "rounded": 32}, "kprobe/trusted": {"bytes": 504, "rounded": 512}}, "rounded_chain": 544}.
Verification source: task commit e9cb255977ad62b8d76bf98b9105419dc458d613; exact shared guest driver commit and file hashes are recorded in verification-source-identity.json before any load.
Raw evidence: /workspaces/kprog-raw/xlsframe86.
Exact next step: Read /workspaces/kprog-raw/xlsframe86/pipeline-status.json, generate.exit, frames.log, bsame.log and summary.log. Complete only a missing step and reuse retained verdicts without loading again. If refused, inspect candidate-measurement/candidate-measurements.json and selected-definitions.json; cell 1291 holds the entry context, cell 1292 holds the volatile integer input, and cell 1325 snapshots cell 1315 plus 32138. Preserve all original volatile cells and source values. Restore e9cb255977 in the next task worktree to continue the measured storage change.
Blocker: no landed acceptance gain.

