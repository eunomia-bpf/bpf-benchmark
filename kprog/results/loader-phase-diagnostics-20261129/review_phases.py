"""Read diagnostic phase records without adding nested or concurrent durations."""
import argparse
import hashlib
import json
from pathlib import Path


def read_records(path):
    data = path.read_bytes()
    rows = []
    for number, line in enumerate(data.splitlines(), 1):
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f'{path}:{number}: expected a JSON object')
        rows.append(dict(line=number, raw=row))
    return dict(path=str(path), sha256=hashlib.sha256(data).hexdigest(), rows=rows)


def review(parent_path, child_path=None):
    parents = read_records(parent_path)
    for row in parents['rows']:
        raw = row['raw']
        # Preserve optional/missing fields as missing, never as zero durations.
        row['seconds'] = {k: v / 1e9 for k, v in raw.items()
                          if k.endswith('_ns') and k not in ('start_ns', 'end_ns')}
        row['nested_within_companion_total'] = [k for k in (
            'companion_map_ptr_extract_ns', 'companion_lookup_spec_ns') if k in raw]
    children = None if child_path is None else read_records(child_path)
    groups = {}
    if children is not None:
        for row in children['rows']:
            raw = row['raw']
            if raw['record'] != 'native_link_stage':
                raise ValueError(f'{child_path}:{row["line"]}: unexpected record kind')
            row['seconds'] = raw['duration_ns'] / 1e9
            key = (raw['pid'], raw['output'], raw['symbol'])
            group = groups.setdefault(key, dict(pid=key[0], output=key[1], symbol=key[2], phases={}))
            group['phases'].setdefault(raw['phase'], []).append(row['line'])
        for group in groups.values():
            group['missing_phases'] = [phase for phase in ('frozen_compile', 'frozen_proof')
                                       if phase not in group['phases']]
            group['repeated_phases'] = [phase for phase, lines in group['phases'].items()
                                        if len(lines) > 1]
    return dict(parents=parents, children=children, child_groups=list(groups.values()),
                child_log_provided=child_path is not None,
                parent_child_join=None,
                interpretation=[
                    'Every raw row is retained, including failures and repeated phases.',
                    'Parent stages overlap nested companion sub-stages; no stage totals are added.',
                    'Child compile/proof intervals are nested within native_link_exec_ns, not extra load time.',
                    'Compiler-wrapper duration includes lock wait, launcher and compiler execution; flock_stdout stays raw.',
                    'Child records lack parent PID/TID/fd and absolute timestamps. No per-load join or concurrency wall-time attribution is inferred.',
                    'An omitted child log or missing phase is unobserved, not zero time or proof that compilation was skipped.',
                    'Historical writer-test input is a schema exercise, never application load-time measurement.',
                ])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parents', type=Path)
    parser.add_argument('--children', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = review(args.parents, args.children)
    with args.output.open('x') as output:
        output.write(json.dumps(result, indent=2) + '\n')
