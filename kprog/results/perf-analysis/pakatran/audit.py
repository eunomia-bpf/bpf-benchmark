#!/usr/bin/env python3
"""Read retained Katran counters, ELF metadata and the run17 linker sources."""
import collections
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
ATTR = ROOT / 'kprog/results/arm64-slow-attribution-20261202'
RETAINED = ROOT / '.cache/qemu-arm64-root'
BUILD = ROOT / 'kprog/results/bench-path-diff-20261201/root-i-build/result.json'
SOURCE = '5aac302f8b5727f564252445d048fffe06724447'
RUN = 'arm64_qemu_corpus_19700101_000002_178698'
RAW = ATTR / 'raw' / RUN / 'details'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def hashed(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': digest(path.read_bytes())}

def source(path):
    return subprocess.check_output(['git', 'show', SOURCE + ':' + path], cwd=ROOT,
                                   stdin=subprocess.DEVNULL)

build = json.loads(BUILD.read_text())
assert build['source_commit'] == SOURCE
inputs = []
for key, expected in build['native_p_hashes'].items():
    if key.startswith('katran/') or key == 'kprog-perf-context-lto':
        item = hashed(RETAINED / 'artifacts/user/native-bpf/arm64' / key)
        assert item['sha256'] == expected, key
        inputs.append(item)
for key, path in [('native_link', RETAINED / 'usr/local/bin/native-link'),
                  ('loader', RETAINED / 'usr/local/lib/bpfrejit/libnative_loader.so')]:
    item = hashed(path)
    assert item['sha256'] == build[key]['sha256'], key
    inputs.append(item)

jpath = RAW / 'apps/katran.json'
logpath = RAW / 'shim-logs/katran.post_rejit.log'
expected_raw = {r['path']: r['sha256'] for r in csv.DictReader(
    (ATTR / 'sources.tsv').open(), delimiter='\t')}
for path in (jpath, logpath):
    item = hashed(path)
    assert item['sha256'] == expected_raw[item['path']]
    inputs.append(item)
app = json.loads(jpath.read_text())
phases = {}
for name in ('baseline', 'post_rejit'):
    values = list(app[name]['bpf'].values())
    eligible = [v for v in values if v['run_cnt_delta'] >= 100]
    calls = sum(v['run_cnt_delta'] for v in eligible)
    time = sum(v['run_time_ns_delta'] for v in eligible)
    phases[name] = {'all_programs': len(values), 'eligible_programs': len(eligible),
                    'calls': calls, 'time_ns': time, 'ns_per_call': time/calls,
                    'programs': values}
log = logpath.read_text()
map_rx = r'BPF_MAP_CREATE type=(\d+) key_size=(\d+) value_size=(\d+) max_entries=(\d+) name=(\S+)'
maps = [dict(zip(('type', 'key_size', 'value_size', 'max_entries', 'name'),
                 [int(t), int(k), int(v), int(n), name]))
        for t, k, v, n, name in re.findall(map_rx, log)]
obj = RETAINED / 'artifacts/user/native-bpf/arm64/katran/balancer.native.o'
with obj.open('rb') as f:
    elf = ELFFile(f)
    symtab = elf.get_section_by_name('.symtab')
    entry, = [s for s in symtab.iter_symbols() if s.name == 'balancer_ingress']
    start, size = entry['st_value'], entry['st_size']
    section = elf.get_section(entry['st_shndx'])
    offset = start - section['sh_addr']
    text = section.data()[offset:offset+size]
    calls, got = [], collections.Counter()
    for relsec in elf.iter_sections():
        if relsec['sh_type'] != 'SHT_RELA' or relsec['sh_info'] != entry['st_shndx']:
            continue
        for r in relsec.iter_relocations():
            if not start <= r['r_offset'] < start + size:
                continue
            target = symtab.get_symbol(r['r_info_sym'])
            if r['r_info_type'] == 283:
                calls.append({'offset': hex(r['r_offset']-start), 'target': target.name,
                              'local': target['st_shndx'] != 'SHN_UNDEF'})
            if r['r_info_type'] == 312:
                got[target.name] += 1
    instruction_sites = {}
    for address, mnemonic in [(0x5fc, "mov x20,x0"), (0x600, "cbnz x0,0x634"),
                               (0x630, "ldr x20,[x20]"), (0x634, "join"),
                               (0xd68, "mov x0,x20"), (0xd6c, "lookup call"),
                               (0x1124, "mov x0,x20"), (0x1130, "update call")]:
        word = int.from_bytes(text[address-start:address-start+4], "little")
        instruction_sites[hex(address)] = {"entry_offset": hex(address-start),
                                           "word": hex(word), "instruction": mnemonic}
    assert instruction_sites["0x5fc"]["word"] == "0xaa0003f4"
    assert instruction_sites["0xd68"]["word"] == "0xaa1403e0"
    frontend = elf.get_section_by_name('.llvmbc').data()
    command = elf.get_section_by_name('.llvmcmd').data().decode().split('\0')
    command = [s for s in command if s]

hot, = [r for r in csv.DictReader((ATTR / 'hot-code.tsv').open(), delimiter='\t')
        if r['app'] == 'katran' and r['version'] == 'run17']
assert digest(text) == hot['symbol_sha256']
external = collections.Counter(c['target'] for c in calls if not c['local'])
assert external == {'bpf_map_lookup_elem': 66, 'bpf_get_smp_processor_id': 2,
                    'bpf_ktime_get_ns': 8, 'bpf_map_update_elem': 4, 'bpf_xdp_adjust_head': 4}
assert len(calls) == 87 and size == 7108
assert all(int(hot[k]) == 0 for k in ('lse_sites', 'exclusive_sites', 'indirect_calls'))

# Pin the code that selected bindings, rather than the current development HEAD.
state = json.loads((ATTR / 'source-state.json').read_text())
anchors = {
    'kprog/x86/native_lab/native_link/src/main.rs': [
        'fn arm64_helper_call_sequence(', 'fn build_arm64_array_lookup(',
        'fn build_arm64_lookup_call_postprocess(', 'let lookup_site = if reloc.target_name',
        'let specialized = frozen_ir::specialize(', 'fn arm64_map_facts(', 'fn arm64_mov_imm64_sequence('],
    'kprog/x86/native_lab/native_link/src/frozen_ir.rs': [
        'pub(super) fn specialize(', 'prog_type != 6', 'LookupKind::LpmTrie',
        'frozen.proof.o'],
    'kprog/x86/perf_context_lto.cpp': [
        'auto Arrays = lowerMapLookups', 'if (ProgType == BPF_PROG_TYPE_XDP)'],
    'kprog/libnativeloader/src/native_loader.cpp': [
        'constexpr const char *kNativeLinkCacheDir', 'LinkerOutput invoke_native_link(',
        'LinkedBlob load_or_link_native_blob(', 'LoadedProgram load_from_fd(',
        'bool configure_lookup_site_for_shape(', '.relocs_path_fmt = nullptr'],
    'kprog/libnativeloader/src/native_loader_trusted.cpp': [
        'const auto optimized = native_context_lto_object', '#if defined(__x86_64__)'],
    'kprog/libnativeloader/src/native_loader_link_schema.hpp': [
        'out.lookup_maps.push_back(NativeLinkArgs::LookupMap{kv.first, link_site});'],
    'kprog/libnativeloader/src/native_loader_link_plan.hpp': [
        'inline std::filesystem::path write_native_link_plan('],
    'kprog/perf/one-image-arm64/Makefile': [
        'mount -t tmpfs tmpfs /tmp', 'unset BPFREJIT_NATIVE_LOADER_REQUIRE_BOUND_PROOF'],
    'vendor/bpf/katran/katran/lib/bpf/balancer.c': [
        'void* lru_map = bpf_map_lookup_elem(&lru_mapping', 'lru_map = &fallback_cache',
        'connection_table_lookup(&dst, &pckt, lru_map'],
    'vendor/bpf/katran/katran/lib/bpf/balancer_maps.h': [
        '} fallback_cache SEC', '} lru_mapping SEC'],
    'vendor/bpf/Makefile': ['-march=armv8-a+lse -mtune=neoverse-n1'],
}
sources = {}
for path, needles in anchors.items():
    data = source(path)
    if path in state['sources']:
        assert digest(data) == state['sources'][path]['sha256'], path
    lines = data.decode().splitlines()
    sources[path] = {'sha256': digest(data), 'anchors': {
        needle: [n for n, line in enumerate(lines, 1) if needle in line] for needle in needles}}
    assert all(sources[path]['anchors'].values())

kernel_revision = subprocess.check_output(["git", "ls-tree", SOURCE, "vendor/linux-framework"],
    cwd=ROOT, stdin=subprocess.DEVNULL, text=True).split()[2]
kernel_sources = {}
for path in ("kernel/bpf/helpers.c", "kernel/bpf/hashtab.c"):
    data = subprocess.check_output(["git", "show", kernel_revision + ":" + path],
        cwd=ROOT / "vendor/linux-framework", stdin=subprocess.DEVNULL)
    kernel_sources[path] = digest(data)

result = {
    'kernel_revision': kernel_revision, 'kernel_source_hashes': kernel_sources,
    'run': RUN, 'source_commit': SOURCE, 'inputs': inputs, 'sources': sources,
    'status': app['status'], 'phases': phases,
    'ratio': phases['baseline']['ns_per_call']/phases['post_rejit']['ns_per_call'],
    'native_installations': log.count('native-loader jit-info native '),
    'native_replacements': log.count('native-loader replaced prog='),
    'map_create_records': maps, 'entry_bytes': size, 'entry_sha256': digest(text),
    'kernel_stage_xdp_ir_reemission': True,
    'ir_map_type_filter': 'LPM only at frozen_ir::specialize',
    'entry_scope': 'Retained P before kernel-stage frozen IR re-emission',
    'frontend_ir_sha256': digest(frontend), 'frontend_ir_bytes': len(frontend),
    'entry_instructions': size//4, 'external_call_histogram': dict(external),
    'call26_sites': calls, 'map_got_load_histogram': dict(sorted(got.items())),
    'stack_accesses': int(hot['stack_accesses']), 'atomic_sites': 0,
    'embedded_compiler_arguments': command,
    'dynamic_lru_instruction_sites': instruction_sites,
    'known_key_example': {'entry_relative_call': '0x44', 'map': 'stats', 'key': 528,
                          'logged_max_entries': 1024, 'logged_value_size': 16},
    'new_timing_runs': 0, 'new_verifier_loads': 0, 'production_lines_changed': 0,
}
(OUT / 'audit.json').write_text(json.dumps(result, indent=2) + '\n')
print('Katran: programs 1/1; installations', result['native_installations'])
print('Run17 ratio %.12f; call histogram %s' % (result['ratio'], dict(external)))
print('Verified inputs:', len(inputs), '; pinned source files:', len(sources))
print('Map GOT loads:', dict(sorted(got.items())))
