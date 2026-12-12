"""Land preserved source after its named B is accepted."""
import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/cxa-argrecover')
TASK = 'cxa-argrecover'
WORK = Path('/var/tmp/kprog-worktrees/kprog-' + TASK)
WT = '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh'


def run(arguments, **kwargs):
    return subprocess.run(arguments, stdin=subprocess.DEVNULL, check=True, **kwargs)


def main():
    paths = json.loads((RAW / 'source-paths.json').read_text())
    producer = json.loads((RAW / 'source.json').read_text())['producer_commit']
    if not WORK.exists():
        run(['bash', WT, 'new', TASK])
        run(['git', '-C', str(WORK), 'apply', '--3way', str(RAW / 'source.patch')])
        until = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)).date().isoformat()
        with (WORK / 'kprog/docs/freeze-open.tsv').open('a') as stream:
            for path in paths:
                stream.write(path + '\t' + until + '\t' + str(RAW) + '/source-identities.json: recover preserved source ' + producer + ' for its accepted named B\t' + TASK + '\n')
        scratch = Path('/var/tmp/kprog-tmp') / TASK / 'recovery-unit'
        scratch.parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        with (RAW / ('recovery-unit-' + stamp + '.txt')).open('w') as output:
            tests = sorted(str(p) for p in (WORK / 'kprog/verify').glob('test_*.py'))
            run([sys.executable, '-m', 'pytest', '-q', '--basetemp=' + str(scratch), *tests],
                cwd=WORK, stdout=output, stderr=subprocess.STDOUT)
        import shutil
        products = [p for p in scratch.rglob('*') if p.is_file() and not p.is_symlink()]
        cleanup = dict(path=str(scratch), files=len(products), bytes=sum(p.stat().st_size for p in products))
        cleanup_path = RAW / ('recovery-cleanup-' + stamp + '.json')
        cleanup_path.write_text(json.dumps(cleanup, indent=2) + '\n')
        shutil.rmtree(scratch)
        if not any(scratch.parent.iterdir()):
            scratch.parent.rmdir()
        with (WORK / 'kprog/docs/cleanup-log.md').open('a') as stream:
            stream.write('\n- ' + stamp + ' ' + TASK + ': removed completed unit compiler products under ' + str(scratch) + '; exact inventory is ' + str(cleanup_path) + '. Unit stdout remains persistent.\n')
        run(['git', '-C', str(WORK), 'status', '--short', '-uno'])
        run(['git', '-C', str(WORK), 'diff', '--stat'])
        run(['git', '-C', str(WORK), 'add', *paths, 'kprog/docs/freeze-open.tsv', 'kprog/docs/cleanup-log.md'])
        run(['git', '-C', str(WORK), 'diff', '--cached', '--stat'])
        run(['git', '-C', str(WORK), 'commit', '-F', str(RAW / 'commit-message.txt')])
    prepared = subprocess.check_output(['git', '-C', str(WORK), 'rev-parse', 'HEAD'], text=True).strip()
    run(['bash', WT, 'land', TASK])
    landed = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
    result = dict(producer_commit=producer,
                  prepared_commit=prepared, landed_commit=landed,
                  time=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (RAW / 'landing.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
