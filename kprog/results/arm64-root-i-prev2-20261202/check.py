#!/usr/bin/env python3
"""Audit indirect calls and use the root's linker for every manifest program."""
import csv, json, re, subprocess, sys
from pathlib import Path

BASE = Path('/workspaces/repository')
OUT = BASE / 'kprog/results/arm64-root-i-prev2-20261202'
APPS = ['otelcol-ebpf-profiler', 'cilium', 'tetragon', 'katran']
def capture(argv):
    return subprocess.check_output(argv, text=True, stdin=subprocess.DEVNULL)

def calls(root, label):
    rows = []
    with (OUT / f'{label}-indirect-calls.txt').open('w') as log:
        for app in APPS:
            for p in sorted((root / 'artifacts/user/native-bpf/arm64' / app).glob('*.native.o')):
                lines = capture(['llvm-objdump-18', '-d', '--no-show-raw-insn', str(p)]).splitlines()
                blr = [i for i, line in enumerate(lines) if re.search(r'\bblr\s+x\d+', line)]
                named = sum('R_AARCH64_CALL26' in line for line in capture(['llvm-readelf-18', '-rW', str(p)]).splitlines())
                rows.append([app, p.name, len(blr), named])
                for i in blr:
                    log.write(f'\n{app}/{p.name}\n' + '\n'.join(lines[max(0, i-12):i+2]) + '\n')
    with (OUT / f'{label}-calls.tsv').open('w') as f:
        w = csv.writer(f, delimiter='\t'); w.writerow(['app', 'object', 'blr', 'call26_relocations']); w.writerows(rows)
    print(label, 'objects', len(rows), 'BLR', sum(r[2] for r in rows), 'CALL26', sum(r[3] for r in rows), flush=True)
    return rows

def links(root, scratch):
    # Reuse the earlier per-program check, with the complete guest-kernel symbol names.
    source = (BASE / 'kprog/results/arm64-root-i-prev-20261202/link_check.py').read_text()
    source = source.replace("'12-19'", "'16-19'").replace('ThreadPoolExecutor(4)', 'ThreadPoolExecutor(2)')
    # Helper addresses come from the guest kernel. Contextual names follow the loader's
    # helper_alias_for_call and kernel bpf_func_proto.func; map addresses remain stand-ins.
    addition = """
import threading
LOG_LOCK = threading.Lock()
LINK_LOG = Path('/workspaces/repository/kprog/results/arm64-root-i-prev2-20261202/link-invocations.jsonl')
SYSTEM_MAP = Path('/workspaces/.agent-state/kprog-ck/build-arm64/System.map')
KERNEL_SYMBOLS = {l.split()[2]: int(l.split()[0], 16) for l in SYSTEM_MAP.read_text().splitlines() if len(l.split()) == 3}
"""
    source = source.replace("LINK = ROOT", addition + "\nLINK = ROOT")
    begin = source.index("    helpers = {h:")
    end = source.index("    maps = ", begin)
    source = source[:begin] + """
    helper_names = {h: h for h in set(HELPERS) | calls - {sym} if h in KERNEL_SYMBOLS}
    aliases = {'bpf_get_prandom_u32': 'bpf_user_rnd_u32',
               'bpf_get_func_ret': 'get_func_ret', 'bpf_get_func_arg': 'get_func_arg',
               'bpf_get_func_arg_cnt': 'get_func_arg_cnt',
               'bpf_fib_lookup': 'bpf_xdp_fib_lookup' if o.get('prog_type') == 6 else 'bpf_skb_fib_lookup'}
    helper_names.update({h: n for h, n in aliases.items() if h in calls and n in KERNEL_SYMBOLS})
    helpers = {h: KERNEL_SYMBOLS[n] for h, n in helper_names.items()}; helpers.update(OFFS)
    (d / 'called-symbols.json').write_text(json.dumps({h: helper_names.get(h) for h in sorted(calls - {sym})}, indent=2))
""" + source[end:]
    source = source.replace("if u not in helpers)", "if u not in helpers and u not in calls)")
    source = source.replace("text=True)", "text=True, stdin=subprocess.DEVNULL)")
    source = source.replace("    return p.returncode, p.stderr.strip().splitlines()", """
    with LOG_LOCK:
        with LINK_LOG.open('a') as log:
            log.write(json.dumps(dict(argv=argv, rc=p.returncode, stdout=p.stdout, stderr=p.stderr)) + chr(10))
    return p.returncode, p.stderr.strip().splitlines()
""")

    # All generated proof objects and blobs are build products, kept in container scratch.
    # The per-program link results and called-symbol records are retained on the PVC.
    sys.argv = ['link_check.py', str(root), str(scratch), str(OUT / 'link-check.tsv'), *APPS]
    exec(compile(source, 'link_check.py', 'exec'), {'__name__': '__main__'})
    records = {str(p.relative_to(scratch)): json.loads(p.read_text())
               for app in APPS for p in (scratch / app).glob('*/*/called-symbols.json')}
    (OUT / 'called-kernel-symbols.json').write_text(json.dumps(records, indent=2) + '\n')
    missing = sorted({h for v in records.values() for h, a in v.items() if a is None and h != 'bpf_tail_call'})
    (OUT / 'called-symbols-not-in-system-map.json').write_text(json.dumps(missing, indent=2) + '\n')
    print('Called names absent from guest System.map:', missing, flush=True)

if __name__ == '__main__':
    root = Path(sys.argv[1])
    if len(sys.argv) == 3 and sys.argv[2] == 'before':
        calls(root, 'before')
    else:
        rows = calls(root, 'after')
        if any(r[2] for r in rows):
            raise SystemExit('Indirect calls require inspection: see after-indirect-calls.txt')
        links(root, Path('/var/tmp/kprog-tmp/rootiprev2/link'))
