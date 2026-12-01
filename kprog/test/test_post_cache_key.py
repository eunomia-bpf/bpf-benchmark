#!/usr/bin/env python3
"""Offline tests: the post cache key depends on content only, never on install paths."""
import importlib.util, os, shutil, sys, tempfile, unittest
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get('KPROG_TEST_TMP', '/var/tmp/kprog-tmp/units'))


def load(root):
    spec = importlib.util.spec_from_file_location('svc_' + str(abs(hash(str(root)))), root/'kprog/trusted_service.py')
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(root/'kprog'))
    try: spec.loader.exec_module(module)
    finally: sys.path.pop(0)
    return module


def install(destination):
    """Copy only the files source_identities reads."""
    names = set(load(REPO).source_identities(2, tools['linker'], None, tools['bounds']))
    for rel in names:
        if rel.startswith(('tool:', 'target_')): continue
        target = destination/rel; target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO/rel, target)


class KeyTests(unittest.TestCase):
    def setUp(self):
        OUT.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=OUT); self.base = Path(self.tmp.name)
        global tools
        tools = dict(linker=self.base/'native-link-a', bounds=self.base/'packet-bounds-a')
        tools['linker'].write_bytes(b'link-1'); tools['bounds'].write_bytes(b'bounds-1')
        self.btf = self.base/'btf-a'; self.btf.write_bytes(b'btf-1')
        self.clang = self.base/'real-clang-a'; self.clang.write_bytes(b'clang-1')
        self.env = {'KPROG_KERNEL_BTF': str(self.btf), 'KPROG_REAL_CLANG': str(self.clang),
                    'KPROG_ARM64_SYSROOT': str(self.base/'sysroot-a')}
        inc = self.base/'sysroot-a/usr/include/aarch64-linux-gnu'; inc.mkdir(parents=True)
        (inc/'h.h').write_text('x')
        for name in ('KPROG_TRUSTED_COMPILE_STATE', 'CLANG'): os.environ.pop(name, None)
        self.patch = unittest.mock.patch.dict(os.environ, self.env); self.patch.start()
        self.root = self.base/'a/service'; install(self.root)
    def tearDown(self): self.patch.stop(); self.tmp.cleanup()
    def key(self, root=None, linker=None, bounds=None):
        svc = load(root or self.root)
        ids = svc.source_identities(2, linker or tools['linker'], None, bounds or tools['bounds'])
        return svc.post_cache_key(2, b'P', 'entry', {'maps': []}, ids), ids
    def test_install_location_does_not_matter(self):
        k1, _ = self.key()
        other = self.base/'b/deeper/opt/bpf-benchmark/svc'; install(other)
        moved = self.base/'elsewhere'; moved.mkdir()
        (moved/'link').write_bytes(b'link-1'); (moved/'pb').write_bytes(b'bounds-1')
        shutil.copy(self.btf, moved/'vmlinux'); shutil.copy(self.clang, moved/'clang')
        shutil.copytree(self.base/'sysroot-a', moved/'sys')
        with unittest.mock.patch.dict(os.environ, {'KPROG_KERNEL_BTF': str(moved/'vmlinux'),
                'KPROG_REAL_CLANG': str(moved/'clang'), 'KPROG_ARM64_SYSROOT': str(moved/'sys')}):
            k2, ids = self.key(other, moved/'link', moved/'pb')
        self.assertEqual(k1, k2)
        self.assertFalse([k for k in ids if k.startswith('/')])
        self.assertNotIn(str(self.base), ' '.join(ids))
    def test_content_changes_change_the_key(self):
        k0, ids = self.key()
        source = self.root/'kprog/arm64/trusted_specializer.py'
        changes = []
        def mutate(path, data):
            old = path.read_bytes(); path.write_bytes(data)
            changes.append(self.key()[0]); path.write_bytes(old)
        mutate(source, source.read_bytes() + b'\n# x\n')
        header = next(p for p in (self.root/'kprog/arm64').glob('*.h'))
        mutate(header, header.read_bytes() + b'\n/* x */\n')
        mutate(tools['linker'], b'link-2'); mutate(tools['bounds'], b'bounds-2')
        mutate(self.btf, b'btf-2'); mutate(self.clang, b'clang-2')
        mutate(self.base/'sysroot-a/usr/include/aarch64-linux-gnu/h.h', b'y')
        self.assertEqual(len(set(changes + [k0])), len(changes) + 1)
        self.assertEqual(self.key()[0], k0)
    def test_p_entry_context_still_in_key(self):
        svc = load(self.root); ids = {'a': '1'}
        base = svc.post_cache_key(2, b'P', 'e', {'m': 1}, ids)
        for args in ((2, b'Q', 'e', {'m': 1}), (2, b'P', 'f', {'m': 1}), (2, b'P', 'e', {'m': 2}), (1, b'P', 'e', {'m': 1})):
            self.assertNotEqual(base, svc.post_cache_key(*args, ids))

import unittest.mock
if __name__ == '__main__': unittest.main()
