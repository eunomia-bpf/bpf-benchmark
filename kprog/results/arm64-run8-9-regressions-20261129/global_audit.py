"""Read mutable-global uses in the direct LLVM call closure of hot ARM entries."""
from pathlib import Path
import collections
import datetime
import json
import os
import re
import subprocess
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAME = r'@(?:"([^"\n]+)"|([-A-Za-z$._0-9]+))'
REFERENCE = re.compile(NAME)


def names(line):
    return [a or b for a, b in REFERENCE.findall(line)]


def module(app, obj, entries):
    source = ROOT / f'vendor/build/native-bpf/arm64/stage/{app}/{obj}.native.o'
    with source.open('rb') as stream:
        bitcode = ELFFile(stream).get_section_by_name('.llvmbc').data()
    command = ['llvm-dis-18', '-o', '-', '-']
    result = subprocess.run(command, input=bitcode, capture_output=True)
    (HERE / f'global-audit-v2-{app}-{obj}.stderr').write_bytes(result.stderr)
    result.check_returncode()
    globals_, functions = {}, {}
    current = None
    for number, line in enumerate(result.stdout.decode().splitlines(), 1):
        refs = names(line)
        if line.startswith('@') and re.search(r'\bglobal\b', line):
            globals_[refs[0]] = dict(line=number, definition=line,
                local=bool(re.search(r'\b(internal|private)\b', line)),
                map_descriptor='section ".maps"' in line)
        elif line.startswith('define '):
            current = refs[0]
            functions[current] = dict(line=number, references=[], calls=set())
        elif line == '}':
            current = None
        elif current is not None:
            if refs:
                functions[current]['references'].append(dict(line=number, instruction=line, names=refs))
            if re.search(r'\b(call|invoke|callbr)\b', line):
                functions[current]['calls'].update(refs)
    reports = []
    for entry in entries:
        if entry not in functions:
            raise ValueError(('Missing entry', source, entry))
        reached, pending = set(), [entry]
        while pending:
            function = pending.pop()
            if function in reached:
                continue
            reached.add(function)
            pending.extend(c for c in functions[function]['calls'] if c in functions)
        uses = collections.defaultdict(list)
        for function in sorted(reached):
            for reference in functions[function]['references']:
                for name in set(reference['names']) & globals_.keys():
                    uses[name].append(dict(function=function, **reference))
        records = []
        for name, refs in sorted(uses.items()):
            g = globals_[name]
            # Preserve stores as candidate evidence: aliases and indirect writes
            # require the compiler's GlobalStatus analysis, not a textual decision.
            stores = [r for r in refs if re.search(r'\b(store|atomicrmw|cmpxchg)\b', r['instruction'])]
            records.append(dict(name=name, **g, references=refs, direct_store_candidates=stores))
        reports.append(dict(entry=entry, direct_function_closure=sorted(reached),
            referenced_mutable_globals=records,
            local_data_candidates=[r for r in records if r['local'] and not r['map_descriptor']],
            external_call_names=sorted({c for f in reached for c in functions[f]['calls']
                                        if c not in functions and c not in globals_})))
    local_uses = []
    for name, definition in globals_.items():
        if not definition['local'] or definition['map_descriptor']:
            continue
        refs = [dict(function=function, **r) for function, body in functions.items()
                for r in body['references'] if name in r['names']]
        local_uses.append(dict(name=name, **definition, references=refs,
            direct_store_candidates=[r for r in refs
                if re.search(r'\b(store|atomicrmw|cmpxchg)\b', r['instruction'])]))
    return dict(app=app, source=str(source), embedded_ir_bytes=len(bitcode), command=command,
        returncode=result.returncode, defined_functions=len(functions),
        mutable_global_definitions=globals_, module_local_data_uses=local_uses, entries=reports)


def main():
    os.sched_setaffinity(0, {16, 18})
    modules = [module('tracee', 'tracee', ['tracepoint__raw_syscalls__sys_exit',
        'sys_exit_init', 'sys_exit_submit', 'trace_sys_enter', 'trace_sys_exit']),
        module('bcc', 'runqlat', ['sched_switch', 'handle_switch']),
        module('cilium', 'bpf_lxc', ['cil_from_container'])]
    modules.append(module('bcc', 'syscount', ['sys_exit']))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        modules=modules, limits=[
            'Current embedded frontend IR precedes load-time specialization; run8/run9 installed code and live plans remain separate.',
            'Direct function-call closure includes explicit named calls. Indirect function-pointer targets and tail-call map targets require runtime binding evidence.',
            'Global reference/store rows are textual evidence; pointer aliases, escapes and write effects require compiler GlobalStatus and source review.',
            'Map descriptors and initializer-only helper slots remain separately identified; a mutable IR declaration alone establishes neither a runtime store nor shared-map access.',
            'Each source object is read in place; llvm-dis performs IR decoding, with production artifacts retained.'])
    (HERE / 'global-audit-v2.json').write_text(json.dumps(report, indent=2)+'\n')
    for m in modules:
        for entry in m['entries']:
            candidates = entry['local_data_candidates']
            print(m['app'], entry['entry'], 'direct_functions', len(entry['direct_function_closure']),
                  'local_globals', len(candidates), 'store_candidates',
                  [(g['name'], len(g['direct_store_candidates'])) for g in candidates
                   if g['direct_store_candidates']])


if __name__ == '__main__':
    main()
