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
        self.clang = self.fake_clang(self.base/'clang-a', 'Ubuntu clang version 18.1.3 (1ubuntu1)', 'x86_64-pc-linux-gnu')
        self.env = {'KPROG_KERNEL_BTF': str(self.btf), 'KPROG_REAL_CLANG': str(self.clang),
                    'KPROG_ARM64_SYSROOT': str(self.base/'sysroot-a')}
        inc = self.base/'sysroot-a/usr/include/aarch64-linux-gnu'; inc.mkdir(parents=True)
        (inc/'h.h').write_text('x')
        for name in ('KPROG_TRUSTED_COMPILE_STATE', 'CLANG'): os.environ.pop(name, None)
        self.patch = unittest.mock.patch.dict(os.environ, self.env); self.patch.start()
        self.root = self.base/'a/service'; install(self.root)
    def fake_clang(self, directory, version, triple):
        """A compiler stand-in: version line, host-dependent Target line, resource headers."""
        (directory/'res/include').mkdir(parents=True, exist_ok=True)
        (directory/'res/include/stddef.h').write_text('/* resource header */')
        exe = directory/'clang'
        exe.write_text(f'#!/bin/sh\ncase "$1" in --version) echo "{version}"; echo "Target: {triple}";; '
                       f'-print-resource-dir) echo {directory}/res;; esac\n# {triple}\n')
        exe.chmod(0o755)
        return exe
    def tearDown(self): self.patch.stop(); self.tmp.cleanup()
    def key(self, root=None, linker=None, bounds=None):
        svc = load(root or self.root)
        ids = svc.source_identities(2, linker or tools['linker'], None, bounds or tools['bounds'])
        return svc.post_cache_key(2, b'P', 'entry', {'maps': []}, ids), ids
    def test_install_location_does_not_matter(self):
        k1, _ = self.key()
        other = self.base/'b/deeper/opt/bpf-benchmark/svc'; install(other)
        moved = self.base/'elsewhere'; moved.mkdir(); (moved/'cl').mkdir()
        (moved/'link').write_bytes(b'link-1'); (moved/'pb').write_bytes(b'bounds-1')
        shutil.copy(self.btf, moved/'vmlinux'); clang = self.fake_clang(moved/'cl', 'Ubuntu clang version 18.1.3 (1ubuntu1)', 'x86_64-pc-linux-gnu')
        shutil.copytree(self.base/'sysroot-a', moved/'sys')
        with unittest.mock.patch.dict(os.environ, {'KPROG_KERNEL_BTF': str(moved/'vmlinux'),
                'KPROG_REAL_CLANG': str(clang), 'KPROG_ARM64_SYSROOT': str(moved/'sys')}):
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
        crate = next((self.root/'kprog/x86/native_lab/native_link/src').rglob('*.rs'))
        mutate(crate, crate.read_bytes() + b'\n// x\n')
        mutate(self.root/'kprog/x86/packet_bounds_ir.cpp', (self.root/'kprog/x86/packet_bounds_ir.cpp').read_bytes() + b'\n// x\n')
        mutate(self.btf, b'btf-2')
        mutate(self.base/'clang-a/res/include/stddef.h', b'/* other */')
        mutate(self.clang, self.clang.read_bytes().replace(b'18.1.3', b'18.1.4'))
        mutate(self.base/'sysroot-a/usr/include/aarch64-linux-gnu/h.h', b'y')
        self.assertEqual(len(set(changes + [k0])), len(changes) + 1)
        self.assertEqual(self.key()[0], k0)
    def test_tool_binaries_by_source_not_bytes(self):
        """An x86-hosted and an arm64-hosted build of the same tools give one key; the compiler's
        host Target line and binary bytes do not matter, its version does."""
        k0, _ = self.key()
        arm = self.base/'arm'; arm.mkdir()
        (arm/'link').write_bytes(b'aarch64 link'); (arm/'pb').write_bytes(b'aarch64 bounds')
        clang = self.fake_clang(arm, 'Ubuntu clang version 18.1.3 (1ubuntu1)', 'aarch64-unknown-linux-gnu')
        with unittest.mock.patch.dict(os.environ, {'KPROG_REAL_CLANG': str(clang)}):
            self.assertEqual(self.key(linker=arm/'link', bounds=arm/'pb')[0], k0)
        other = self.fake_clang(self.base/'v19', 'Ubuntu clang version 19.1.0 (1)', 'x86_64-pc-linux-gnu')
        with unittest.mock.patch.dict(os.environ, {'KPROG_REAL_CLANG': str(other)}):
            self.assertNotEqual(self.key()[0], k0)
    def test_p_entry_context_still_in_key(self):
        svc = load(self.root); ids = {'a': '1'}
        base = svc.post_cache_key(2, b'P', 'e', {'m': 1}, ids)
        for args in ((2, b'Q', 'e', {'m': 1}), (2, b'P', 'f', {'m': 1}), (2, b'P', 'e', {'m': 2}), (1, b'P', 'e', {'m': 1})):
            self.assertNotEqual(base, svc.post_cache_key(*args, ids))

import unittest.mock
if __name__ == '__main__': unittest.main()
