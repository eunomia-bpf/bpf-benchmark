"""Account current-image receipts and installed bytes without building or loading."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / 'code-size-parts-20261129'
sys.path.insert(0, str(OLD))
import parts_x86 as parts
import audit_x86_helpers as helpers
from decode_x86 import masked_matches


def module(path):
    spec = importlib.util.spec_from_file_location('retained_reader', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def reference(path):
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


original_ranges = parts.helper_ranges


def current_ranges(code, plan, native):
    regions = original_ranges(code, plan, native)
    rows = code['instructions']
    if not native:
        regions += [dict(start=r['start'], end=r['end'], names=['kernel direct tail'])
                    for r in helpers.direct_tail_regions(rows)]
        regions += [dict(start=r['start'], end=r['end'], names=[r['name']])
                    for r in helpers.jit_small_inlines(rows, plan)]
        return regions
    # The current emitter folds only the bounds check and relaxes local Jccs.
    # Match its common failure target and final indirect transfer, retaining
    # slot/null/counter/cleanup instructions inside the source-defined region.
    by_offset = {r['offset']: r for r in rows}
    for index, row in enumerate(rows):
        if row['hex'] != '89d2':
            continue
        for candidate in rows[index + 1:index + 8]:
            if not re.fullmatch(r'jae\s+0x[0-9a-f]+', candidate['text']):
                continue
            end = int(candidate['text'].split('0x')[1], 16)
            site = [r for r in rows if row['offset'] <= r['offset'] < end]
            if (site and site[-1]['text'] == 'jmp    rcx' and
                    any(r['hex'] == '4885c9' for r in site) and
                    any(r['hex'] == '48833821' for r in site) and
                    by_offset.get(end - 2, {}).get('hex') == 'ffe1'):
                regions.append(dict(start=row['offset'], end=end,
                                    names=['current indirect tail (including cleanup)']))
            break
    return regions


parts.helper_ranges = current_ranges


def partition(pair, capture, output):
    progs = capture / 'post_rejit-start/progs'
    paths = {}
    for side in ('original', 'native'):
        matches = list(progs.glob('prog-' + str(pair[side]['id']) + '-*.jited.bin'))
        if not matches:
            return dict(missing_installed_side=side, paired_receipt=pair)
        path, = matches
        paths[side] = path
    installed = paths['native'].read_bytes()
    matches = []
    cache = capture / 'post_rejit-start/linkcache'
    for blob in sorted(cache.glob('*/*.blob.bin')):
        if not 0 <= len(installed) - blob.stat().st_size <= 256:
            continue
        key = blob.name.split('.')[0]
        frozen = list(blob.parent.glob(key + '.*blob.frozen.proof.o'))
        if not frozen:
            continue
        frozen, = frozen
        elf = ELFFile(io.BytesIO(frozen.read_bytes()))
        functions = [s for s in elf.get_section_by_name('.symtab').iter_symbols()
                     if s['st_info']['type'] == 'STT_FUNC']
        if not any(s['st_value'] == 0 and s['st_info']['bind'] != 'STB_LOCAL'
                   and s.name.startswith(pair['native']['name']) for s in functions):
            continue
        companions = [blob, blob.with_name(key + '.relocs.bin'),
                      blob.with_name(key + '.map-patches.tsv')]
        candidate = dict(cache_key=key,
            retained=[dict(output=str(p.relative_to(ROOT))) for p in companions])
        match = masked_matches(candidate, installed)
        if len(match['offsets']) == 1:
            matches.append((match, blob, frozen, functions))
    if not matches:
        return dict(missing_cache_body=True, paired_receipt=pair,
                    installed_evidence={k: reference(v) for k, v in paths.items()})
    match, blob, frozen, functions = matches[0]
    if len(matches) != 1:
        raise ValueError(('Ambiguous whole-body binding', pair, matches))
    key = blob.name.split('.')[0]
    plan_path, = blob.parent.glob(key + '.*link-plan.json')
    plan = json.loads(plan_path.read_text())
    codes = {}
    evidence = [blob, frozen, plan_path, blob.with_name(key + '.relocs.bin'),
                blob.with_name(key + '.map-patches.tsv')]
    for side, path in paths.items():
        code = parts.decode(path, output, str(pair['native']['id']) + '-' + side)
        funcs = path.with_name(path.name.replace('.jited.bin', '.funcs.txt'))
        code['functions'] = helpers.function_list(funcs)
        if sum(f['bytes'] for f in code['functions']) != path.stat().st_size:
            raise ValueError(('Function lengths', funcs))
        if path.stat().st_size != pair[side]['jited_bytes']:
            raise ValueError(('Installed/receipt length', path, pair[side]))
        codes[side] = code
        evidence += [path, funcs]
    start = match['offsets'][0]
    end = start + match['blob_bytes']
    code = codes['native']
    code.update(payload_start=start, native_relocations=match['relocations'])
    targets = sorted({int(m[1], 16) for row in code['instructions']
                      if (m := re.fullmatch(r'call\s+0x([0-9a-f]+)', row['text']))
                      and start <= int(m[1], 16) < end})
    locals_ = sorted((s for s in functions if s['st_value'] > 0),
                     key=lambda s: s['st_value'])
    if len(targets) != len(locals_):
        raise ValueError(('Local-function binding', blob, targets, locals_))
    shared = []
    for index, symbol in enumerate(locals_):
        stop = targets[index + 1] if index + 1 < len(targets) else end
        # Link-time helper expansion and branch relaxation change extents.
        # Internal CALL destinations delimit the installed functions; the
        # proof's ordered symbols identify them but do not size the result.
        shared.append(dict(start=targets[index], end=stop, name=symbol.name,
                           proof_bytes=symbol['st_size']))
    jit_shared = [dict(start=f['offset'], end=f['offset'] + f['bytes'],
                       name='kernel local subprogram') for f in codes['original']['functions'][1:]]
    return dict(paired_receipt=pair, cache_match=match, plan=str(plan_path.relative_to(ROOT)),
        evidence=[reference(p) for p in evidence],
        native=parts.account(code, plan, True, (start, end), shared),
        jit=parts.account(codes['original'], plan, False, shared=jit_shared))


def main():
    os.sched_setaffinity(0, {16, 18})
    parser = argparse.ArgumentParser()
    parser.add_argument('stage')
    parser.add_argument('--census-only', action='store_true')
    args = parser.parse_args()
    stage = args.stage
    output = HERE / stage
    output.mkdir(exist_ok=False)
    size = module(HERE.parent / 'code-size-20261129/measure.py')
    check = HERE.parent / 'core-header-route-20261128/x86-check-cache-publication-20261129'
    x86 = json.loads(check.with_name(check.name + '-controller.json').read_text())
    arm = json.loads((HERE.parent / 'native-local-data-20261128/arm-cache-publication-20261129-check/controller.json').read_text())
    rows, rank = [], []
    for arch, control in [('x86', x86), ('arm64', arm)]:
        for record in control['checks']:
            app, run = record['app'], Path(record['run'])
            log = run / ('details/shim-logs/' + app.replace('/', '__') + '.post_rejit.log')
            expected = (record['native_events']['installed_count'] if arch == 'x86'
                        else record['native']['installed'])
            row = size.row(arch, app, control['image'], record['app_status'],
                           str(log.relative_to(ROOT)), log.read_text(), expected)
            row['log_evidence'] = reference(log)
            row['parts'] = []
            data = json.loads(Path(record['app_json']).read_text())
            phase = data['post_rejit']
            hot = max(phase['bpf'].values(), key=lambda x: x['run_time_ns_delta']) if phase and phase['bpf'] else None
            row['hot_counter'] = hot
            pairs = {p['native']['id']: p for p in row['pairs']}
            row['hot_pair'] = pairs.get(hot['id']) if hot else None
            if arch == 'x86' and not args.census_only:
                capture = check / 'observations' / run.name
                available = [p for p in row['pairs'] if all(list((capture / 'post_rejit-start/progs').glob(
                    'prog-' + str(p[side]['id']) + '-*.jited.bin')) for side in ('original', 'native'))]
                selected = []
                if row['hot_pair']:
                    selected.append(('hot', row['hot_pair']))
                if available:
                    largest = max(available, key=lambda p: p['native']['jited_bytes'])
                    if all(p['native']['id'] != largest['native']['id'] for _, p in selected):
                        selected.append(('largest captured native body (supplemental)', largest))
                for selection, pair in selected:
                    result = partition(pair, capture, output)
                    result['selection'] = selection
                    row['parts'].append(result)
                    if 'native' in result:
                        for category, count in result['native']['parts'].items():
                            jit = result['jit']['parts'].get(category, 0)
                            if count > jit:
                                rank.append(dict(app=app, selection=selection, native_id=pair['native']['id'],
                                    category=category, native_bytes=count, jit_bytes=jit, excess_bytes=count-jit))
            elif arch == 'arm64':
                row['instruction_limit'] = 'This ARM check retains receipts/counters, not installed instruction dumps.'
            rows.append(row)
    rank.sort(key=lambda r: r['excess_bytes'], reverse=True)
    report = dict(order='Coordinator2026-11-29T22:29Z under todo0 2026-11-28T15:52Z',
        rows=rows, ranked_positive_part_differences=rank, census_only=args.census_only,
        arm_closed_cases=len(arm['checks']), arm_batch_status=arm['status'],
        method='Same paired-load totals and disjoint parts as code-size-20261129 and code-size-parts-20261129; hot=max post BPF time. Supplementary largest captured body explicitly separate when hot capture is absent/different.',
        limits=['Positive part differences are physical byte excess, not proof of redundant or dead work.',
                'Stack accesses include useful keys/locals/spills. Unrecognized helpers remain in remaining_body.',
                'ARM incomplete cases and missing installed instructions are not filled from older images.',
                'All loaded instances enter census totals; hot bodies and supplemental bodies are separate from app totals.',
                'Source and record reads only; images, kernel, P, flags and benchmark unchanged.'])
    (HERE / (stage + '.json')).write_text(json.dumps(report, indent=2) + '\n')
    for row in rows:
        print(row['architecture'], row['app'], row['paired_loads'], row['jit_bytes'], row['native_bytes'], row['native_over_jit'])
    print('RANK', json.dumps(rank[:12]))


if __name__ == '__main__':
    main()
