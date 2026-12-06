from pathlib import Path
s=Path(__file__).with_name("result.md").read_text()
Path("/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal155/result.md").write_text(s)
