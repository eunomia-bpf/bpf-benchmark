"""Record one finite command with the formal lane's assigned resources.

Usage: python3 run_lean_resources.py RAW_DIRECTORY LABEL COMMAND [ARG ...]
Coordinator assignment, 2026-11-29T09:17Z: CPUs20-23, four workers, 48GiB.
"""
from pathlib import Path
import json
import os
import resource
import subprocess
import sys
import time


def main() -> int:
    raw = Path(sys.argv[1])
    name = sys.argv[2]
    requested = sys.argv[3:]
    command = ["-j4" if arg == "-j1" else arg for arg in requested] if "lean" in requested else requested
    log = raw / (name + ".log")
    receipt = raw / (name + ".json")
    if not command or log.exists() or receipt.exists():
        raise RuntimeError("command required; raw result name must be unused")
    os.sched_setaffinity(0, {20, 21, 22, 23})
    resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
    start = time.time()
    with log.open("x") as output:
        result = subprocess.run(
            ["nice", "-n", "0", *command],
            cwd=Path(__file__).resolve().parents[1],
            env={**os.environ, "LEAN_NUM_THREADS": "4"},
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
    receipt.write_text(json.dumps({
        "requested_command": requested,
        "command": command,
        "exit": result.returncode,
        "seconds": time.time() - start,
        "cpu_set": [20, 21, 22, 23],
        "workers": 4,
        "nice": 0,
        "address_space_bytes": 48 * 1024**3,
        "timing_lock": "not-taken; coordinator 2026-11-29T00:17Z",
        "resource_assignment": "coordinator 2026-11-29T09:17Z; next invocations only",
    }, indent=2) + "\n")
    print(log.read_text()[-3000:])
    print("EXIT", result.returncode)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
