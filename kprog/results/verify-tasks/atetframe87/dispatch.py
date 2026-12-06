from pathlib import Path
R=Path('/workspaces/kprog-raw/atetframe87')
assert (R/'load-prepare.rc').read_text().strip()=='0'
p=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/atetframe87-001.sh')
assert not p.exists() and not (p.parent.parent/'done'/p.name).exists()
if (R/'load-requests.tsv').read_text().strip():
 p.write_text((R/'relay-request.txt').read_text());print('dispatched')
else:print('no new reserved objects')
