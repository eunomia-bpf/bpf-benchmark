#!/usr/bin/env python3
"""Offline checks of the 0529 arm64 root. Usage: check_root.py ROOT OUTDIR
1. framework files of the root against blobs of bd6fae74be (git hash-object vs git ls-tree), and the files that differ
   between bd6fae74be and 82ec89cb4 / HEAD within the same set of paths;
2. executable sections and function symbols of each staged P object against armprev's root A (bd6fae74be P, no proof step);
3. proof/native/manifest file counts per app;
4. root h unchanged (hashes of the files this root replaced, read in root h).
"""
import hashlib, os, subprocess, sys, tempfile
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
REPO = '/workspaces/repository'
A = Path('/workspaces/kprog-raw/arm64-prev-version-root-20261201'); H = Path(REPO) / '.cache/qemu-arm64-root'
def git(*a): return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True, check=True).stdout
# 1. framework
sets = {'runner': ['__init__.py', 'config', 'libs', 'suites', 'assets'], 'corpus': ['driver.py', 'config', 'inputs'], 'micro': ['catalog.py', 'driver.py', 'config']}
rows = ['path\tstate_vs_bd6fae74be\tvs_82ec89cb4\tvs_HEAD']
tot = {'equal': 0, 'differs': 0, 'missing_in_root': 0}
def blobs(commit, d):
    out = git('ls-tree', '-r', commit, '--', d)
    return {l.split('\t', 1)[1]: l.split()[2] for l in out.splitlines() if l}
for top, subs in sets.items():
    for s in subs:
        d = f'{top}/{s}'
        b6 = blobs('bd6fae74be', d); b8 = blobs('82ec89cb4', d); bh = blobs('HEAD', d)
        for p, sha in sorted(b6.items()):
            f = ROOT / 'workspaces/repository' / p
            if not f.exists(): st = 'missing_in_root'
            else:
                h = subprocess.run(['git', '-C', REPO, 'hash-object', str(f)], capture_output=True, text=True, check=True).stdout.strip()
                st = 'equal' if h == sha else 'differs'
            tot[st] += 1
            rows.append(f'{p}\t{st}\t{"same" if b8.get(p) == sha else "differs" if p in b8 else "absent"}\t{"same" if bh.get(p) == sha else "differs" if p in bh else "absent"}')
        for p in sorted(set(b8) - set(b6)): rows.append(f'{p}\tnot-in-bd6\tonly-in-82ec89cb4\t-')
(OUT / 'framework-check.tsv').write_text('\n'.join(rows) + '\n')
extra = []
for top in sets:
    for f in sorted((ROOT / 'workspaces/repository' / top).rglob('*')):
        rel = str(f.relative_to(ROOT / 'workspaces/repository'))
        if f.is_file() and 'results' not in rel.split('/') and 'build-arm64-llvmbpf' not in rel and not any(rel in l for l in rows) and '__pycache__' not in rel: extra.append(rel)
summary = [f'framework files of bd6fae74be compared: {sum(tot.values())}: {tot}', f'files in the root (outside results, build dirs) not in bd6fae74be: {extra}']
# 2. P vs root A
N = 'artifacts/user/native-bpf/arm64'
def info(p):
    with p.open('rb') as s:
        e = ELFFile(s); code = b''.join(sec.data() for sec in e.iter_sections() if sec['sh_flags'] & 4 and sec['sh_type'] == 'SHT_PROGBITS')
        funcs = sum(1 for sym in e.get_section_by_name('.symtab').iter_symbols() if sym['st_info']['type'] == 'STT_FUNC' and sym['st_shndx'] != 'SHN_UNDEF')
    return len(code), hashlib.sha256(code).hexdigest()[:16], funcs
def merged(p):
    # root A's staging merged .text.* sections with merge-text.ld (current vendor/bpf staging); the 05-29/30 Makefile stages the raw object
    t = tempfile.mkdtemp(prefix='merge-', dir='/var/tmp/kprog-tmp'); o = Path(t) / 'm.o'
    subprocess.run(['aarch64-linux-gnu-ld', '-r', '-T', REPO + '/vendor/bpf/merge-text.ld', str(p), '-o', str(o)], check=True)
    r = info(o); os.unlink(o); os.rmdir(t); return r
prow = ['app\tobject\tcode_bytes_rootA\tcode_bytes_this\tcode_equal\tfuncs_rootA\tfuncs_this\tcode_bytes_this_after_merge_text\tequal_after_merge_text']
neq = 0; nmeq = 0; nobj = 0
for app in ('bcc', 'cilium', 'katran', 'otelcol-ebpf-profiler', 'tetragon', 'tracee'):
    for p in sorted((ROOT / N / app).glob('*.native.o')):
        a = A / N / app / p.name
        x = info(a) if a.exists() else None; y = info(p); nobj += 1
        eq = bool(x) and x[:2] == y[:2]; neq += eq
        m = merged(p); meq = bool(x) and x[:2] == m[:2]; nmeq += meq
        prow.append('\t'.join([app, p.name, str(x[0]) if x else '-', str(y[0]), str(eq), str(x[2]) if x else '-', str(y[2]), str(m[0]), str(meq)]))
    for a in sorted((A / N / app).glob('*.native.o')):
        if not (ROOT / N / app / a.name).exists(): prow.append(f'{app}\t{a.name}\t{info(a)[0]}\t-\t-\t-\t-')
(OUT / 'p-compare-rootA.tsv').write_text('\n'.join(prow) + '\n')
summary.append(f'P objects: {nobj} in this root, {neq} with executable sections equal to root A (bd6fae74be P); {nmeq} equal after the same merge-text.ld step root A was staged with (root A has {sum(1 for a in (A / N).rglob("*.native.o"))} objects)')
# 3. counts
for app in ('bcc', 'cilium', 'katran', 'otelcol-ebpf-profiler', 'tetragon', 'tracee'):
    d = ROOT / N / app
    summary.append(f'{app}: native.o={len(list(d.glob("*.native.o")))} proof.o={len(list(d.glob("*.proof.o")))} manifest={int((d / "manifest.json").exists())}')
# 4. root h unchanged / files replaced here are different files
for rel in ('usr/local/bin/native-link', 'usr/local/lib/bpfrejit/libnative_loader.so', 'usr/local/lib/bpfrejit/libbpfrejit_shim.so', 'artifacts/kinsn/bpf_arm64_native_lab.ko', 'qemu-init'):
    a = ROOT / rel; h = H / rel
    summary.append(f'{rel}: this root {hashlib.sha256(a.read_bytes()).hexdigest()[:16]} (inode {a.stat().st_ino}); root h {hashlib.sha256(h.read_bytes()).hexdigest()[:16]} (inode {h.stat().st_ino})')
(OUT / 'summary.txt').write_text('\n'.join(summary) + '\n'); print('\n'.join(summary))
