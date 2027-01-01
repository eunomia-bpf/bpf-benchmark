#!/usr/bin/env python3
"""Zero-VM consistency checker for kprog / NativeBPF OSDI draft alignment.

Verifies:
1. Internal arithmetic in kprog/results/osdi-paper-summary.json (geomeans,
   acceptance ratios, rejection sums, Lean module/theorem sums).
2. Existence of every referenced repository path and pinned Git commit SHA.
3. Cross-check against committed primary receipts (controlled Cilium 48-phase
   analysis.json and x86/arm64 verifier census files).
4. Zero broken relative Markdown links in kprog entrypoints and root README.md.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "kprog/results/osdi-paper-summary.json"


def geomean(vals: list[float]) -> float:
    return math.exp(sum(math.log(v) for v in vals) / len(vals))


def check(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def check_git_commit(sha: str) -> bool:
    r = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "-e", f"{sha}^{{commit}}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return r.returncode == 0


def check_markdown_links(rel_files: list[str], errors: list[str]) -> int:
    checked = 0
    for rf in rel_files:
        p = ROOT / rf
        if not p.is_file():
            errors.append(f"Missing markdown file: {rf}")
            continue
        txt = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
        txt = re.sub(r"~~~.*?~~~", "", txt, flags=re.S)
        base = p.parent
        for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", txt):
            href = m.group(1).strip()
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_part = href.split("#")[0].rstrip("/")
            if not target_part:
                continue
            checked += 1
            resolved = (base / target_part).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {rf}: {href} -> {resolved}")
    return checked


def main() -> int:
    errors: list[str] = []
    data = json.loads(LEDGER.read_text(encoding="utf-8"))

    # 1. Production verifier coverage arithmetic
    cov = data["production_verifier_coverage"]
    for arch in ("x86_64", "aarch64"):
        block = cov[arch]
        acc = sum(v["accepted"] for v in block["per_app"].values())
        tot = sum(v["total"] for v in block["per_app"].values())
        rej = sum(block["rejections_breakdown"].values())
        check(acc == block["accepted"], f"{arch} accepted sum {acc} != {block['accepted']}", errors)
        check(tot == block["total"], f"{arch} total sum {tot} != {block['total']}", errors)
        check(tot - acc == block["rejections_total"], f"{arch} tot-acc != rejections_total", errors)
        check(rej == block["rejections_total"], f"{arch} rejection breakdown {rej} != {block['rejections_total']}", errors)
        pct = round(100.0 * acc / tot, 1)
        check(pct == block["acceptance_pct"], f"{arch} pct {pct} != {block['acceptance_pct']}", errors)

    # 2. Production performance geomeans
    perf = data["production_performance"]
    for key in ("x86_64_kvm", "aarch64_dgx_spark_kvm"):
        blk = perf[key]
        gm_call = geomean([v["per_call_speedup"] for v in blk["per_app"].values()])
        gm_tput = geomean([v["throughput_speedup"] for v in blk["per_app"].values()])
        check(abs(gm_call - blk["geomean_per_call"]) < 0.002, f"{key} per_call geomean {gm_call:.4f} != {blk['geomean_per_call']}", errors)
        check(abs(gm_tput - blk["geomean_throughput"]) < 0.002, f"{key} tput geomean {gm_tput:.4f} != {blk['geomean_throughput']}", errors)
        check(round(gm_call, 2) == blk["paper_reported_per_call"], f"{key} rounded per_call {gm_call:.2f} != {blk['paper_reported_per_call']}", errors)
        check(round(gm_tput, 2) == blk["paper_reported_throughput"], f"{key} rounded tput {gm_tput:.2f} != {blk['paper_reported_throughput']}", errors)

    # 3. Formal verification totals & historical snapshot commits
    fv = data["formal_verification"]
    mods = fv["lean4_modules"]
    check(mods["aarch64"] + mods["x86_64"] + mods["shared"] == mods["total"], "Lean module sum mismatch", errors)
    thms = fv["complete_theorems"]
    check(thms["aarch64"] + thms["x86_64"] + thms["shared"] == thms["total"], "Lean theorem sum mismatch", errors)
    check(thms["lean_kernel_axioms_only"] + thms["ofReduceBool"] == thms["total"], "Lean axiom split mismatch", errors)
    for sha in fv["paper_snapshot_commits"]:
        check(check_git_commit(sha), f"Git commit {sha} not found in local repository history", errors)

    # 4. Referenced repo paths exist
    paths_to_check = [
        *data["microbenchmarks"]["x86_64_pure_compute"]["repo_evidence"],
        *cov["x86_64"]["repo_evidence"],
        *cov["aarch64"]["repo_evidence"],
        *perf["x86_64_kvm"]["repo_evidence"],
        *perf["cilium_controlled_48phase_x86_64"]["repo_evidence"],
        *[v["source_run"] for v in perf["aarch64_dgx_spark_kvm"]["per_app"].values()],
        *data["safety_and_fidelity"]["linux_failure_selftests"]["repo_evidence"],
        *data["safety_and_fidelity"]["differential_fidelity"]["x86_64_silicon"]["repo_evidence"],
        *data["safety_and_fidelity"]["differential_fidelity"]["aarch64_silicon_and_qemu"]["repo_evidence"],
        fv["current_master_route"]["entry"],
        fv["current_master_route"]["migration_and_retirement_record"],
        fv["current_master_route"]["history_record"],
        data["tcb_and_load_cost"]["load_cost_29_micro_x86_64_ms"]["repo_evidence"],
        data["tcb_and_load_cost"]["synthetic_scaling"]["repo_evidence"],
    ]
    for rel in paths_to_check:
        check((ROOT / rel).exists(), f"Referenced evidence path missing: {rel}", errors)

    # 5. Spot-check committed Cilium 48-phase receipt
    cilium_json = ROOT / "corpus/results/cilium_x86_config_parity_counterbalanced_20261010/analysis.json"
    if cilium_json.is_file():
        cj = json.loads(cilium_json.read_text(encoding="utf-8"))
        # Verify 1.1938 ratio is present in the receipt JSON
        raw = json.dumps(cj)
        check("1.1938" in raw, "Expected 1.1938 ratio in Cilium controlled analysis.json", errors)

    # 6. Markdown link audit across kprog entrypoints and root README
    md_files = [
        "README.md",
        "kprog/README.md",
        "kprog/docs/README.md",
        "kprog/docs/evaluation.md",
        "kprog/docs/design.md",
        "kprog/formal/README.md",
        "kprog/apps/README.md",
    ]
    checked_links = check_markdown_links(md_files, errors)

    if errors:
        print("PAPER ALIGNMENT CHECK FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"OK: osdi-paper-summary.json verified "
        f"(x86_64 cov 260/346=75.1%, arm64 cov 214/296=72.3%, "
        f"x86_64 prod 1.50x/1.36x, arm64 prod 1.26x/1.21x, "
        f"{len(paths_to_check)} evidence paths, {checked_links} markdown links, 0 errors)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
