"""Record current static entry code and baseline shape comparisons."""
from pathlib import Path
import datetime
import json
import os
import subprocess
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    os.sched_setaffinity(0, {16, 18})
    data = json.loads((HERE / 'comparison.json').read_text())
    entries = []
    targets = [('tracee', 'tracee', 'tracepoint__raw_syscalls__sys_exit'),
               ('tracee', 'tracee', 'sys_exit_init'),
               ('tracee', 'tracee', 'sys_exit_submit'),
               ('bcc', 'syscount', 'sys_exit'),
               ('bcc', 'runqlat', 'sched_switch'),
               ('bcc', 'runqlat', 'handle_switch'),
               ('cilium', 'bpf_lxc', 'cil_from_container')]
    for app, module, name in targets:
        source = ROOT / f'vendor/build/native-bpf/arm64/stage/{app}/{module}.native.o'
        with source.open('rb') as stream:
            elf = ELFFile(stream)
            syms = elf.get_section_by_name('.symtab')
            matches = [s for s in syms.iter_symbols() if s.name == name]
            if len(matches) != 1:
                raise ValueError(('Entry symbol ambiguity', name, len(matches)))
            symbol = matches[0]
            start, end = symbol['st_value'], symbol['st_value']+symbol['st_size']
            refs = []
            for section in elf.iter_sections():
                if section['sh_type'] != 'SHT_RELA' or section['sh_info'] != symbol['st_shndx']:
                    continue
                for r in section.iter_relocations():
                    if start <= r['r_offset'] < end:
                        target = syms.get_symbol(r['r_info_sym'])
                        target_section = target['st_shndx']
                        candidates = []
                        if r['r_info_type'] == 283 and isinstance(target_section, int):
                            address = target['st_value'] + r['r_addend']
                            candidates = [s.name for s in syms.iter_symbols()
                                if s['st_info']['type'] == 'STT_FUNC'
                                and s['st_shndx'] == target_section and s['st_value'] == address]
                        refs.append(dict(offset=r['r_offset']-start, type=r['r_info_type'],
                                         symbol=target.name, target_section=target_section,
                                         target_value=target['st_value'],
                                         direct_callee_candidates=candidates, addend=r['r_addend']))
        command = ['llvm-objdump', '-dr', '--no-show-raw-insn',
                   '--disassemble-symbols='+name, str(source)]
        result = subprocess.run(command, text=True, capture_output=True)
        stem = f'current-static-{app}-{name}'
        (HERE / (stem+'.stdout')).write_text(result.stdout)
        (HERE / (stem+'.stderr')).write_text(result.stderr)
        result.check_returncode()
        entries.append(dict(app=app, module=module, symbol=name, source=str(source),
            static_symbol_bytes=end-start, references=refs, command=command,
            returncode=result.returncode, disassembly=stem+'.stdout'))
    shapes = []
    for app, report in data['apps'].items():
        for change in report['native_tag_comparison']:
            if change['ns_per_call_change'] is None:
                continue
            item = dict(app=app, original_key=change['key'], runs={})
            for run in ('run8', 'run9'):
                native = change[run]
                signature = {(r['installation']['original']['name'],
                              r['installation']['original']['jited_bytes'],
                              r['installation']['original']['xlated_bytes'])
                             for r in native['rows']}
                baseline = [r for r in report[run]['phases']['baseline']['rows']
                            if (r['name'], r['bytes_jited'], r['bytes_xlated']) in signature]
                calls = sum(r['run_cnt_delta'] for r in baseline)
                ns = sum(r['run_time_ns_delta'] for r in baseline)
                item['runs'][run] = dict(native_ns_per_call=native['ns_per_call'],
                    native_calls=native['calls'], baseline_shape_candidates=baseline,
                    baseline_shape_ns_per_call=ns/calls if calls else None)
            shapes.append(item)
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        static_entries=entries, baseline_shape_comparisons=shapes,
        context_sources=['kprog/results/arm64-spark-run8-20261126/README.md',
                         'kprog/results/arm64-spark-run9-20261129/README.md'],
        context='Run8 records DeepSeek paused; run9 records DeepSeek kept serving.',
        limits=[
            'Current static P code precedes frozen-scalar LTO, entry rewrite and installed relocation.',
            'Baseline candidates match name/JIT length/translated length only; original baseline tags remain uncaptured.',
            'A matching wrapper tag establishes original BPF instruction identity, not target program/map contents.',
            'Tail-call target work can contribute to the entry invocation time; inspect target code and live map bindings.',
            'Serving-state and baseline shifts are measured-run context, not isolated causal attribution.'])
    (HERE / 'source-audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print('Static entries', len(entries), 'baseline shape comparisons', len(shapes))
    for item in shapes:
        if item['original_key'][1] in ('tracepoint__raw', 'sys_exit', 'sched_switch', 'cil_from_contai'):
            print(item['app'], item['original_key'], {r: (
                x['baseline_shape_ns_per_call'], x['native_ns_per_call'])
                for r, x in item['runs'].items()})


if __name__ == '__main__':
    main()
