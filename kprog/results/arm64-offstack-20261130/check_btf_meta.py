"""Offline BTF identity and metadata audit; never loads BPF/modules or boots a guest.

Compile the exact current kernel identifier/FUNC-meta functions for the host.
This checks those metadata rules, not the complete kernel BTF verifier.
"""
import ctypes
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/repository')
KERNEL = ROOT / 'vendor/linux-framework'
BUILD = Path('/workspaces/.agent-state/kprog-ck/build-arm64')
SPARK = Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/spark-boot-20261130')
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
SCRATCH = Path('/var/tmp/kprog-tmp/perf/btf-meta-host')
SCRATCH.mkdir(parents=True, exist_ok=True)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def section(path, name):
    with path.open('rb') as stream:
        sec = ELFFile(stream).get_section_by_name(name)
        return sec.data() if sec is not None else None

source = (KERNEL/'kernel/bpf/btf.c').read_text()
functions = {}
for name in ['btf_name_offset_valid', '__btf_name_char_ok', 'btf_str_by_offset',
             'btf_name_valid_identifier', 'btf_func_check_meta']:
    marker = source.index(name + '(')
    begin = source.rfind('\n', 0, marker) + 1
    start = source.index('{', marker)
    depth, end = 1, start + 1
    while depth:
        depth += (source[end] == '{') - (source[end] == '}')
        end += 1
    functions[name] = source[begin:end]
prelude = r"""
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <ctype.h>
#include <errno.h>
#include <linux/btf.h>
typedef uint32_t u32;
typedef int32_t s32;
#define KSYM_NAME_LEN 512
#define BTF_STR_OFFSET_VALID(x) ((x) <= BTF_MAX_NAME_OFFSET)
struct btf { struct btf_header hdr; const char *strings; u32 start_str_off; struct btf *base_btf; };
struct btf_verifier_env { struct btf *btf; };
#define btf_verifier_log_type(...) ((void)0)
static unsigned btf_type_vlen(const struct btf_type *t) { return BTF_INFO_VLEN(t->info); }
static unsigned btf_type_kflag(const struct btf_type *t) { return BTF_INFO_KFLAG(t->info); }
"""
wrappers = r"""
int identifier(u32 offset, const char *pool, u32 len) {
 struct btf b = {.hdr = {.str_len = len}, .strings = pool};
 if (!btf_name_offset_valid(&b, offset)) return -2;
 return btf_name_valid_identifier(&b, offset) ? 0 : -22;
}
int func_meta(u32 name, u32 info, u32 ref, const char *pool, u32 len) {
 struct btf b = {.hdr = {.str_len = len}, .strings = pool};
 struct btf_verifier_env e = {.btf = &b};
 struct btf_type t = {.name_off = name, .info = info, .type = ref};
 if (!btf_name_offset_valid(&b, name)) return -2;
 return btf_func_check_meta(&e, &t, 0);
}
"""
c_source = prelude + '\n'.join(functions.values()) + wrappers
(SCRATCH/'check.c').write_text(c_source)
command = ['cc', '-shared', '-fPIC', '-O2', '-Wall', '-Wextra', '-Wno-unused-parameter',
           '-o', str(SCRATCH/'check.so'), str(SCRATCH/'check.c')]
compile_result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(OUT/'host-compile.log').write_text(compile_result.stdout)
assert compile_result.returncode == 0, compile_result.stdout
lib = ctypes.CDLL(str(SCRATCH/'check.so'))
lib.identifier.argtypes = [ctypes.c_uint32, ctypes.c_char_p, ctypes.c_uint32]
lib.func_meta.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32,
                         ctypes.c_char_p, ctypes.c_uint32]
sizes = {1:4, 2:0, 3:12, 4:12, 5:12, 6:8, 7:0, 8:0, 9:0, 10:0,
         11:0, 12:0, 13:8, 14:4, 15:12, 16:0, 17:4, 18:0, 19:12}

def parse(blob, base_strings=b'', start_id=1):
    magic, version, flags, header, off, size, soff, slen = struct.unpack_from('<HBBIIIII', blob)
    assert (magic, version, flags) == (0xeb9f, 1, 0)
    assert header+soff+slen <= len(blob)
    strings = base_strings + blob[header+soff:header+soff+slen]
    rows, pos, end = [], header+off, header+off+size
    while pos < end:
        name, info, ref = struct.unpack_from('<III', blob, pos)
        kind, vlen = info >> 24 & 31, info & 65535
        assert kind in sizes and not info & ~0x9f00ffff
        length = 12 + sizes[kind] * (vlen if kind in (4, 5, 6, 13, 15, 19) else 1)
        assert pos+length <= end
        text = None
        if name < len(strings):
            stop = strings.find(b'\0', name)
            assert stop != -1
            text = strings[name:stop].decode(errors='replace')
        rows.append(dict(id=start_id+len(rows), kind=kind, name_off=name,
                         name=text, info=info, ref=ref, vlen=vlen, offset=pos))
        pos += length
    assert pos == end
    return rows, strings

def audit(blob, base_strings=b'', start_id=1):
    rows, strings = parse(blob, base_strings, start_id)
    failures, name_failures = [], []
    for row in rows:
        if row['kind'] == 12:
            rc = lib.func_meta(row['name_off'], row['info'], row['ref'], strings, len(strings))
            if rc: failures.append(dict(row, result=rc))
        # Name checks on types and members/enum entries. These use
        # the kernel identifier routine but do not claim full kind meta checks.
        required = row['kind'] in (7, 8, 12, 14)
        checked = row['kind'] in (4, 5, 6, 7, 8, 12, 14, 19)
        offsets = [('type', row['name_off'], required)] if checked else []
        kind, vlen, pos = row['kind'], row['vlen'], row['offset']+12
        if kind in (4, 5, 6, 19):
            stride = sizes[kind]
            for i in range(vlen):
                offset = struct.unpack_from('<I', blob, pos+i*stride)[0]
                offsets.append((f'field[{i}]', offset, kind in (6, 19)))
        for location, offset, required in offsets:
            if required or offset:
                rc = lib.identifier(offset, strings, len(strings))
                if rc: name_failures.append(dict(type_id=row['id'], location=location,
                    name_off=offset, result=rc))
    return dict(types=len(rows), functions=sum(r['kind']==12 for r in rows),
        func_meta_failures=len(failures), first_func_failure=failures[0] if failures else None,
        identifier_failures=len(name_failures), first_identifier_failure=name_failures[0] if name_failures else None), rows, strings

vmlinux_btf = section(BUILD/'vmlinux', '.BTF')
base, base_rows, base_strings = audit(vmlinux_btf)
with (BUILD/'vmlinux').open('rb') as stream:
    sym = ELFFile(stream).get_section_by_name('.symtab')
    addr = lambda name: sym.get_symbol_by_name(name)[0]['st_value']
    offset = addr('__start_BTF') - addr('_text')
    assert addr('__stop_BTF')-addr('__start_BTF') == len(vmlinux_btf)
spark_image, canonical = (SPARK/'Image').read_bytes(), (BUILD/'arch/arm64/boot/Image').read_bytes()
assert spark_image == canonical
embedded = spark_image[offset:offset+len(vmlinux_btf)]
assert embedded == vmlinux_btf
assert base['func_meta_failures'] == 0 and base['identifier_failures'] == 0
modules = []
for path in sorted((SPARK/'root').rglob('*.ko')):
    blob = section(path, '.BTF')
    assert blob is not None
    distilled = section(path, '.BTF.base')
    strings, start = base_strings, len(base_rows)+1
    if distilled:
        distilled_rows, strings = parse(distilled)
        start = len(distilled_rows)+1
    summary, rows, pool = audit(blob, strings, start)
    modules.append(dict(path=str(path), sha256=digest(path.read_bytes()),
        btf_sha256=digest(blob), btf_base_sha256=digest(distilled) if distilled else None,
        split_start_id=start, **summary))
for record in modules:
    path = record['path']
    marker = '/lib/modules/7.0.0-rc2+/kernel/'
    if marker not in path:
        continue
    current_path = BUILD/path.split(marker, 1)[1]
    assert current_path.exists(), current_path
    blob = section(current_path, '.BTF')
    summary, _, _ = audit(blob, base_strings, len(base_rows)+1)
    record['current_build'] = dict(path=str(current_path), btf_sha256=digest(blob), **summary)
    assert summary['func_meta_failures']==0 and summary['identifier_failures']==0, current_path
x86_btf = section(Path('/workspaces/.agent-state/kprog-ck/build-x86/vmlinux'), '.BTF')
x86_checks, _, _ = audit(x86_btf)
assert x86_checks['func_meta_failures']==0 and x86_checks['identifier_failures']==0
preload_path = SPARK/'root/artifacts/lib/modules/7.0.0-rc2+/kernel/kernel/bpf/preload/bpf_preload.ko'
preload = next(m for m in modules if m['path']==str(preload_path))
current_blob = section(BUILD/'kernel/bpf/preload/bpf_preload.ko', '.BTF')
current, current_rows, _ = audit(current_blob, base_strings, len(base_rows)+1)
old_blob = section(preload_path, '.BTF')
old_rows, _ = parse(old_blob, base_strings, len(base_rows)+1)
old_target = next(r for r in old_rows if r['id']==126272)
new_target = next(r for r in current_rows if r['id']==126272)
assert preload['first_func_failure']['id']==126272 and old_target['name']=='' and old_target['ref']==126272
assert current['func_meta_failures']==0 and current['identifier_failures']==0
# Name offsets in the old module differ by84. Its raw FUNC prototype reference
# differs by8; the new matching module resolves the proper local FUNC_PROTO.
new_proto = next(r for r in current_rows if r['id']==new_target['ref'])
assert new_proto['kind']==13
report = dict(at=datetime.now(timezone.utc).isoformat(), order='COORDINATOR2026-11-30T09:18Z',
    scope='Offline exact kernel identifier/FUNC-meta checks and structural BTF walk; not a complete kernel verifier or a guest/module load',
    source=dict(path=str(KERNEL/'kernel/bpf/btf.c'), sha256=digest(source.encode()),
        extracted_functions={name:dict(sha256=digest(text.encode()),source=text) for name,text in functions.items()},
        generated_host_source_sha256=digest(c_source.encode()), compile_command=command),
    image=dict(spark=str(SPARK/'Image'), canonical=str(BUILD/'arch/arm64/boot/Image'),
        bytes=len(canonical), sha256=digest(canonical), byte_equal=True,
        embedded_btf_offset=offset, btf_bytes=len(embedded), btf_sha256=digest(embedded),
        embedded_equals_vmlinux=True, checks=base, reported_id_in_vmlinux=False),
    x86_vmlinux=dict(btf_sha256=digest(x86_btf), checks=x86_checks),
    modules=modules,
    matching_log_signature=dict(module=preload, target=old_target,
        current_build_module=str(BUILD/'kernel/bpf/preload/bpf_preload.ko'),
        current_btf_sha256=digest(current_blob), current_checks=current,
        current_same_id=new_target, current_prototype=new_proto,
        name_offset_difference=old_target['name_off']-new_target['name_off'],
        prototype_id_difference=old_target['ref']-new_target['ref']),
    conclusions=['Actual Spark Image exactly equals canonical Image; both embedded BTF and vmlinux have126256 types and pass these metadata/name checks.',
        'Retained bpf_preload.ko split BTF paired with canonical base reproduces logged126272 FUNC empty name/ref126272; current-build module BTF is different and passes.',
        'BPF preload can request_module while mounting bpffs (kernel/bpf/inode.c); early uptime alone does not exclude module validation.',
        'Evidence points to stale guest module BTF paired with a newer base, not a demonstrated invalid canonical vmlinux name. Do not rebuild/alter valid base or disable BTF based solely on early timestamp.'],
    next_step='Compare/package matching current-build kernel modules through existing artifact recipe; retain current Image and kernel source. Actual guest acceptance still required.')
(OUT/'kernel-meta-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(image=report['image'], modules=len(modules),
    modules_with_FUNC_failure=sum(bool(m['func_meta_failures']) for m in modules),
    modules_with_identifier_failure=sum(bool(m['identifier_failures']) for m in modules),
    preload=report['matching_log_signature']),indent=2))
