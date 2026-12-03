"""Recount formal source declarations and audit the recorded legacy retirement.
Run from any directory: python3 kprog/formal/results/m5-m6-recount-20261203/recount.py
These are source inventories; theorem counts do not establish ISA coverage.
"""
from pathlib import Path
import hashlib
import json
import re

DIRECTORY = Path(__file__).resolve().parent
FORMAL = DIRECTORY.parents[1]
REPOSITORY = FORMAL.parents[1]
DECLARATION = re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(theorem|lemma)\s+([^\s:(]+)')


def write(name, value):
    (DIRECTORY / name).write_text(json.dumps(value, indent=2) + '\n')


def main():
    counts = {}
    files = sorted((FORMAL / 'KProgFormal').rglob('*.lean'))
    for path in files:
        if 'Clight' in path.relative_to(FORMAL).parts:
            continue
        source = path.read_text()
        category = 'ClightRefinement' if 'ClightRefinement' in path.parts else 'other_active'
        count = counts.setdefault(category, {'modules': 0, 'declarations': 0})
        count['modules'] += 1
        for match in DECLARATION.finditer(source):
            count['declarations'] += 1
    write('source-counts.json', {'local_modules_including_root': len(files) + 1,
                               'declaration_basis': 'source theorem/lemma headers, including private declarations',
                               'categories': counts})
    applications = {}
    for application in ['Cilium', 'BCC', 'Katran', 'OTel', 'Tetragon', 'Tracee']:
        selected = list((FORMAL / 'KProgFormal/ClightRefinement').glob('*' + application + '*.lean'))
        applications[application] = {'modules': len(selected), 'theorem_lemma_declarations': sum(
            len(DECLARATION.findall(path.read_text())) for path in selected)}
    write('application-counts.json', {'basis': 'application-named ClightRefinement sources',
                                     'before': applications, 'after': applications})
    old = json.loads((FORMAL / 'results/legacy-retirement/deleted.json').read_text())
    retirement = {category: {'listed': len(rows), 'still_present': [row['path'] for row in rows
                  if (FORMAL / row['path']).exists()]} for category, rows in old.items()}
    write('legacy-retirement-audit.json', retirement)
    before = json.loads((DIRECTORY / 'frozen-before.json').read_text())
    changed = [name for name, digest in before.items()
               if not (REPOSITORY / name).is_file()
               or hashlib.sha256((REPOSITORY / name).read_bytes()).hexdigest() != digest]
    write('frozen-after.json', {'files': len(before), 'changed_since_start': changed})
    print(json.dumps({'source_counts': counts, 'applications': applications,
                      'retired_paths': sum(len(rows) for rows in old.values()),
                      'legacy_still_present': sum(len(row['still_present']) for row in retirement.values()),
                      'frozen_files': len(before), 'frozen_changed': changed}, indent=2))


if __name__ == '__main__':
    main()
