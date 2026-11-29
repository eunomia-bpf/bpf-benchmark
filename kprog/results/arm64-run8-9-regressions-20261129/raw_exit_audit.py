"""Read retained Tracee counters, current P instructions and emitter provenance."""
from pathlib import Path
import datetime
import json
import os
import subprocess
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SYMBOLS = ('tracepoint__raw_syscalls__sys_exit', 'sys_exit_init', 'sys_exit_submit')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True)


def function(source, name):
    start = source.index('fn ' + name + '(')
    brace = source.index('{', start)
    depth = 1
    pos = brace + 1
    while depth:
        depth += (source[pos] == '{') - (source[pos] == '}')
        pos += 1
    return source[start:pos]


def main():
    os.sched_setaffinity(0, {16, 18})
    destination = OUT / 'raw-exit-current-review.json'
    if destination.exists():
        raise RuntimeError('Output already exists: ' + str(destination))
    comparison = json.loads((OUT / 'comparison.json').read_text())['apps']['tracee__monitor']
    groups = [g for g in comparison['native_tag_comparison']
              if g['key'][2] == '63696dbb67b3069f']
    if len(groups) != 1:
        raise RuntimeError(('Ambiguous raw exit group', len(groups)))
    targets = {run: {phase: [r for r in comparison[run]['phases'][phase]['rows']
                            if r['name'] in SYMBOLS[1:]]
                     for phase in ('baseline', 'post_rejit')}
               for run in ('run8', 'run9')}
    source = ROOT / '.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/tracee/tracee.native.o'
    canonical = ROOT / 'vendor/build/native-bpf/arm64/stage/tracee/tracee.native.o'
    same = source.read_bytes() == canonical.read_bytes()
    if not same:
        raise RuntimeError('Current image P differs from canonical stage')
    entries = []
    with source.open('rb') as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name('.symtab')
        for name in SYMBOLS:
            matches = [s for s in table.iter_symbols() if s.name == name]
            if len(matches) != 1:
                raise RuntimeError(('Ambiguous P symbol', name, len(matches)))
            symbol = matches[0]
            start, size = symbol['st_value'], symbol['st_size']
            text = elf.get_section(symbol['st_shndx']).data()[start:start+size]
            command = ['llvm-objdump', '-dr', '--disassemble-symbols=' + name, str(source)]
            proc = subprocess.run(command, capture_output=True)
            stem = 'raw-exit-current-' + name
            (OUT / (stem + '.stdout')).write_bytes(proc.stdout)
            (OUT / (stem + '.stderr')).write_bytes(proc.stderr)
            proc.check_returncode()
            entries.append(dict(symbol=name, bytes=size, text_hex=text.hex(),
                                command=command, returncode=proc.returncode,
                                disassembly=stem + '.stdout'))
    linker_path = 'kprog/x86/native_lab/native_link/src/main.rs'
    sources = {revision: git('show', revision + ':' + linker_path)
               for revision in ('b993404db', '989b76dd6', 'HEAD')}
    emitters = {revision: function(text, 'build_arm64_tail_call_inline')
                for revision, text in sources.items()}
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=git('rev-parse', 'HEAD').strip(), raw_exit_group=groups[0],
                  tail_target_counter_rows=targets, current_P=str(source),
                  canonical_P=str(canonical), current_image_P_equals_stage=same,
                  current_static_entries=entries, tail_call_emitter_sources=emitters,
                  tail_call_emitter_equal=len(set(emitters.values())) == 1,
                  run8_image_record='/workspaces/kprog-raw/coordinator/arm64-run8-20261126/image.log',
                  missing_inputs=[
                      'No root.run8-20261126 path found under local /workspaces/kprog-raw.',
                      'Retained Spark run8/run9 root subtrees contain corpus results, not native P or installed code.',
                      'Old/new installed raw_exit and tail-target instructions, live program-array slots and resolved binding plans.'],
                  scope=[
                      'Current image P is static pre-load-time-LTO code, not installed native instructions.',
                      'Zero separate tail-target counter rows do not exclude work reached by tail call.',
                      'Unchanged emitter source does not prove identical installed code or runtime binding.',
                      'The 368-byte installed entry lengths exclude tail-target code and do not establish byte equality.',
                      'No additional native work or common repair established without old/new executable inputs.'])
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print('Current P entries:', len(entries), '; tail-call emitter source equal:', report['tail_call_emitter_equal'])


if __name__ == '__main__':
    main()
