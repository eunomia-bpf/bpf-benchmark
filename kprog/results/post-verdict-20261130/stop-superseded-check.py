#!/usr/bin/env python3
"""End the exact old-image check selected by coordinator 2026-11-30T17:17Z."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, signal

out = Path('/workspaces/kprog-raw/perf/post-verdict-20261130/both-fixes-frozen-check-20261130T131829Z')
def process(pid):
    try:
        stat = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
        return dict(pid=pid, ppid=int(stat[1]), pgid=int(stat[2]), start_ticks=int(stat[19]),
                    command=Path(f'/proc/{pid}/cmdline').read_bytes().replace(b'\0', b' ').decode())
    except FileNotFoundError:
        return None
root = process(102869)
guest = process(136434)
assert root and 'run-check.py' in root['command'] and str(out) in root['command']
assert guest and guest['pgid'] == root['pid'] and 'qemu-system-x86_64' in guest['command']
processes = [v for p in Path('/proc').iterdir() if p.name.isdecimal()
             and (v := process(int(p.name))) and v['pgid'] == root['pid']]
assert all(v['pid'] != 117855 for v in processes)
r = dict(at=datetime.now(timezone.utc).isoformat(), order='COORDINATOR 2026-11-30T17:17Z',
         reason='Prior b5f3 image lacks llc-18; end old check, preserve logs and unblock queued corrected build.',
         processes=processes, builder_before=process(117855), signals=[])
fds = {}
try:
    for p in processes:
        fd = os.pidfd_open(p['pid']); fds[p['pid']] = fd
        assert process(p['pid'])['start_ticks'] == p['start_ticks']
    # Freeze the controller and loop first so terminating Tracee cannot start Katran.
    for pid in [102869, 102879, 102882]:
        assert pid in fds
        signal.pidfd_send_signal(fds[pid], signal.SIGSTOP)
        r['signals'].append([pid, 'SIGSTOP'])
    for p in reversed(processes):
        signal.pidfd_send_signal(fds[p['pid']], signal.SIGTERM)
        r['signals'].append([p['pid'], 'SIGTERM'])
    for pid in [102882, 102879, 102869]:
        signal.pidfd_send_signal(fds[pid], signal.SIGCONT)
        r['signals'].append([pid, 'SIGCONT'])
finally:
    for fd in fds.values(): os.close(fd)
p = out/'coordinator-stop.json'
p.write_text(json.dumps(r, indent=2)+'\n')
with p.open('rb') as f: os.fsync(f.fileno())
print(json.dumps(dict(at=r['at'], signaled_pids=[p['pid'] for p in processes], builder_preserved=117855)))
