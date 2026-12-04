#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus18
P=kprog/results/verify-census-x86/20261204T0137Z-fixed-master
python3 "$R/report.py" < /dev/null
mkdir -p "/workspaces/repository/$P"
cp "$R/receipt/"* "/workspaces/repository/$P/"
mapfile -t files < <(python3 -c 'from pathlib import Path; print("\n".join(str(p.relative_to("/workspaces/repository")) for p in sorted(Path("/workspaces/repository/kprog/results/verify-census-x86/20261204T0137Z-fixed-master").iterdir()) if p.is_file()))' < /dev/null)
python3 -c 'import json; from pathlib import Path; r=Path("/workspaces/kprog-raw/xcensus18"); d=json.loads((r/"receipt/audit.json").read_text()); title="Record the fixed-revision x86 per-program census" if d["complete"] else "Record fixed-revision x86 census progress"; (r/"commit-message.txt").write_text(title+"\n\nPin generation to 252f7ed9822c22cf9d1bf84ffff1127d948164e3, retain equivalent B verdicts, reserve first loads, and record completed and pending requests against the landed-source ledger.\n")' < /dev/null
bash /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh xcensus18 "$R/commit-message.txt" "${files[@]}"
