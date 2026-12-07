Tracee post-LSEu4v: before 0/1 accepted; after on landed source 0/1 accepted. Recorded x86 baseline 299/385; application totals belong to the census.
Candidate b936e3aadfc0fa77b3603485512552673d38bd26: preserve the positive interval by serializing the proven nonzero request minus one through two byte cells, then restoring the bias before publishing the native alias. All native values and exits stay equivalent.
15 source tests passed in the predecessor, including all 4095 target requests, all 65535 nonzero two-byte requests, and 735 ordered byte-copy comparisons.
Outcome: changed B refused; one load; indexed. Verdict: refused. Frame: {'object': '/workspaces/kprog-raw/xlsframe119/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o', 'frames': {'.text': {'bytes': 0, 'rounded': 0}, 'kprobe/trusted': {'bytes': 512, 'rounded': 512}}, 'rounded_chain': 512}. Production landed: False. Error: none.
B at 8804541b47: refused, 16777217 processed; P0x1654 region visits 5302200; P0x349a head visits 9670.
B at 0a0ee1c601: refused, 21580 processed; first refusal B444593; P0x1654 region visits 8830; P0x349a head visits 2. The early interval refusal accounts for this distinct completed run.
Current B visits: {
  "request": "post-LSEu4v",
  "candidate": "b936e3aadfc0fa77b3603485512552673d38bd26",
  "B_sha256": "f08e49c59b71b13c9e7e0b46a6f65a3cb21ea1a9007c67bb133a6a278ada0ef9",
  "processed": 1057677,
  "unmapped_visits": 127735,
  "P1654_region_visits": 348835,
  "P1654_region_percent": 32.98124096486924,
  "sites": {
    "0x1654": {
      "first_B": 146128,
      "first_B_visits": 5,
      "all_lowered_instruction_visits": 78
    },
    "0x349a": {
      "first_B": 195801,
      "first_B_visits": 1276,
      "all_lowered_instruction_visits": 1839
    },
    "0x349f": {
      "first_B": 195827,
      "first_B_visits": 16,
      "all_lowered_instruction_visits": 861
    },
    "0x1b3a": {
      "first_B": 195880,
      "first_B_visits": 49,
      "all_lowered_instruction_visits": 314
    },
    "0x350b": {
      "first_B": 240074,
      "first_B_visits": 11,
      "all_lowered_instruction_visits": 34
    },
    "0x3522": {
      "first_B": 240098,
      "first_B_visits": 10,
      "all_lowered_instruction_visits": 40
    }
  },
  "load_count": 1
}

Exact next step: Inspect the first-load refusal instruction and its native mapping in the retained state window; preserve the request interval and address the measured next value. Read visit-summary.json alongside P0x1654 5302200 and P0x349a 9670 at 8804541b47. Do not reload the indexed B.
Blockers: no landed acceptance gain.
Background: pipeline finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe119.
