#!/usr/bin/env python3
"""Inner-map shapes of the map-in-map outer maps each request's program used, from the run's own shim log.

usage: inner_shapes.py REQUESTS.tsv OUT_DIR
For every request that uses a map-in-map (type 12 or 13 in its metadata) OUT_DIR/<run>-<post>.json maps the outer map name
to {map_type, key_size, value_size, max_entries, map_flags}: the template (inner map) the application passed when it created
the outer map that this program was loaded against.
Resolution, all from files the run recorded:
  request post-X  -> kprog-verdict line (evidence dir, source_prog_id) of the run's post_rejit shim log
  source_prog_id  -> `native-loader jit-info original ... id=` + `replaced ... source=/tmp/bpfrejit_<pid>_<hash>.bpf` lines (program hash)
  program hash    -> the BPF_PROG_LOAD line with that hash on the same thread (the program's original bytecode is
                     post-X/source.bpf.o; the hash is the shim's, with map-load immediates zeroed)
  outer map       -> the latest successful BPF_MAP_CREATE of that outer map in the process before that BPF_PROG_LOAD (the application's
                     libbpf duplicates map fds, so the logged fds are not the program's); its inner template is the map the same thread
                     created right before it
The shim log prints map names cut to 15 characters; metadata map names are matched on that prefix together with type, key size,
value size and max entries. map_flags are not in the log: BPF_F_NO_PREALLOC for LPM tries (the kernel requires it) and for
Katran's vip_to_down_reals_map inner (balancer_maps.h), 0 otherwise.
"""
import bisect, collections, json, re, sys
from pathlib import Path

NO_PREALLOC = 1
LINE = re.compile(r'^\[\S+ pid=(\d+) tid=(\d+)\] (.*)$')
CREATE = re.compile(r'BPF_MAP_CREATE type=(\d+) key_size=(\d+) value_size=(\d+) max_entries=(\d+) name=(\S*)')
CREATED = re.compile(r'  MAP_CREATE -> fd=(-?\d+) errno=')
LOAD = re.compile(r'BPF_PROG_LOAD .* hash=([0-9a-f]{16}) ')
ORIG = re.compile(r'native-loader jit-info original fd=\d+ id=(\d+) ')
REPL = re.compile(r'native-loader replaced prog=\S* original_fd=\d+ .*source=/tmp/bpfrejit_\d+_([0-9a-f]{16})\.bpf')

class Log:
    def __init__(self, path):
        self.maps = collections.defaultdict(lambda: ([], []))     # (pid, name prefix, type, key, value, max) -> (line indexes, creates)
        self.loads = collections.defaultdict(list)                # (tid, hash) -> [(line index, pid)]
        self.prog_hash = {}                                       # source prog id -> (tid, hash, line index)
        self.verdict = {}                                         # evidence dir name -> source_prog_id
        pend, last_ok, orig = {}, {}, {}
        for i, raw in enumerate(Path(path).read_text(errors='replace').splitlines()):
            if raw.startswith('kprog-verdict '):
                v = json.loads(raw[len('kprog-verdict '):])
                self.verdict[Path(v['evidence']).name] = v['source_prog_id']
                continue
            m = LINE.match(raw)
            if not m: continue
            pid, tid, rest = m[1], m[2], m[3]
            if (c := CREATE.match(rest)):
                pend[tid] = dict(type=int(c[1]), key=int(c[2]), value=int(c[3]), max=int(c[4]), name=c[5], inner=None)
            elif (c := CREATED.match(rest)):
                cur = pend.pop(tid, None)
                if cur is None or int(c[1]) < 0: continue
                if cur['type'] in (12, 13): cur['inner'] = last_ok.get(tid)
                idx, creates = self.maps[(pid, cur['name'], cur['type'], cur['key'], cur['value'], cur['max'])]
                idx.append(i); creates.append(cur)
                last_ok[tid] = cur
            elif (c := LOAD.match(rest)):
                self.loads[(tid, c[1])].append((i, pid))
            elif (c := ORIG.match(rest)):
                orig[tid] = int(c[1])
            elif (c := REPL.match(rest)) and tid in orig:
                self.prog_hash[orig.pop(tid)] = (tid, c[1], i)

    def prog_load(self, post):
        """(line index, pid) of the BPF_PROG_LOAD of the program behind request post-X."""
        tid, h, rline = self.prog_hash[self.verdict[post]]
        return [x for x in self.loads[(tid, h)] if x[0] < rline][-1]

def shape(inner):
    flags = NO_PREALLOC if inner['type'] == 11 else 0
    return dict(map_type=inner['type'], key_size=inner['key'], value_size=inner['value'], max_entries=inner['max'], map_flags=flags)

def main(req, out):
    Path(out).mkdir(parents=True, exist_ok=True)
    logs, n = {}, 0
    for line in Path(req).read_text().splitlines():
        run, app, post, entry, native, meta = line.split('\t')[:6]
        if not entry: continue
        md = json.loads(Path(meta).read_text())
        outers = [m for m in md['maps'] if m['map_type'] in (12, 13)]
        if not outers: continue
        shim = Path(native).parents[3]
        if run not in logs:
            logs[run] = [Log(p) for p in sorted(shim.glob('*.post_rejit.log'))]
        try:
            log = next(l for l in logs[run] if post in l.verdict)
            li, pid = log.prog_load(post)
        except (StopIteration, KeyError, IndexError):
            raise SystemExit(f'{run}-{post}: missing recorded inner shape for map {outers[0]["name"]}') from None
        res = {}
        for m in outers:
            idx, creates = log.maps.get((pid, m['name'][:15], m['map_type'], m['key_size'], m['value_size'], m['max_entries']), ([], []))
            k = bisect.bisect_left(idx, li) - 1
            if k < 0 or creates[k]['inner'] is None:
                raise SystemExit(f'{run}-{post}: missing recorded inner shape for map {m["name"]}')
            res[m['name']] = shape(creates[k]['inner'])
            if m['name'] == 'vip_to_down_reals_map': res[m['name']]['map_flags'] = NO_PREALLOC
        (Path(out) / f'{run}-{post}.json').write_text(json.dumps(res, indent=1, sort_keys=True))
        n += 1
    print(n, 'requests with map-in-map')

if __name__ == '__main__': main(*sys.argv[1:3])
