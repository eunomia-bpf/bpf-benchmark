"""Catch temporary measurement metadata changing frames or executable bytes."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
from arm64_frame_layout import frame_measurement_mir, compact_arm64_mir_locations


@pytest.fixture(scope='module')
def compiled(tmp_path_factory):
    directory = tmp_path_factory.mktemp('frame-debug')
    source = directory / 'input.c'
    source.write_text('''struct cell { unsigned long value; };
static __attribute__((always_inline)) inline unsigned long load(struct cell *p) {
  return p->value + 3;
}
unsigned long probe(struct cell *p) {
  volatile unsigned long scratch[4];
  scratch[1] = load(p);
  for (unsigned long i = 0; i < p->value; ++i)
    scratch[1] += i;
  return scratch[1];
}
''')
    bitcode, original = directory / 'input.bc', directory / 'original.mir'
    subprocess.run(['clang-18', '-target', 'bpf', '-O2', '-g', '-emit-llvm',
                    '-c', str(source), '-o', str(bitcode)], check=True,
                   capture_output=True)
    command = ['llc-18', '-O2', '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096']
    subprocess.run([*command, '-stop-before=prologepilog', str(bitcode),
                    '-o', str(original)], check=True, capture_output=True)
    text = original.read_text()
    reduced = directory / 'measurement.mir'
    reduced.write_text(frame_measurement_mir(text))
    outer = directory / 'outer.mir'
    outer.write_text(compact_arm64_mir_locations(text))
    frames, binaries, objects = [], [], []
    for name, path in [('original', original), ('measurement', reduced), ('outer', outer)]:
        measured = directory / (name + '.frame.mir')
        obj, binary = directory / (name + '.o'), directory / (name + '.bin')
        subprocess.run([*command, '-start-before=prologepilog',
                        '-stop-after=prologepilog', str(path), '-o', str(measured)],
                       check=True, capture_output=True)
        frames.append(re.findall(r'^  stackSize: +(\d+)$', measured.read_text(), re.M))
        emitted = subprocess.run([*command, '-start-before=prologepilog', '-filetype=obj',
                                  str(path), '-o', str(obj)], check=True, capture_output=True)
        assert not emitted.stderr, emitted.stderr.decode()
        subprocess.run(['llvm-objcopy-18', '-O', 'binary', '--only-section=.text',
                        str(obj), str(binary)], check=True, capture_output=True)
        binaries.append(binary.read_bytes())
        objects.append(obj)
    return text, reduced.read_text(), frames, binaries, outer.read_text(), objects


def test_measurement_keeps_stack_sizes_and_executable_instructions(compiled):
    original, reduced, frames, binaries = compiled[:4]
    assert 'inlinedAt:' in original
    assert reduced.count('!DILocation(') < original.count('!DILocation(')
    assert frames[0] and frames[0] == frames[1] == frames[2]
    assert any(int(size) > 0 for size in frames[0])
    assert binaries[0] and binaries[0] == binaries[1] == binaries[2]


def test_measurement_keeps_machine_operands_and_memory_annotations(compiled):
    original, reduced, _, _ = compiled[:4]
    def operations(text):
        body = text.split('body:             |', 1)[1]
        body = '\n'.join(line for line in body.splitlines() if not line.lstrip().startswith(('DBG_', '#dbg_')))
        body = re.sub(r', debug-location !\d+', '', body)
        return re.sub(r'!\d+', '!metadata', body)
    assert operations(original) == operations(reduced) == operations(compiled[4])
    assert 'volatile store' in reduced
    assert 'from %ir.' in reduced


def test_measurement_preserves_quoted_metadata_spelling(compiled):
    original, _, _, _ = compiled[:4]
    marker = r'  !9999999 = !{!"!DILocation(line: 12, scope: !9999998)"}'
    original = original.replace('  !llvm.module.flags =',
                                '  !spelling = !{!9999999}\n' + marker + '\n  !llvm.module.flags =')
    reduced = frame_measurement_mir(original)
    assert marker in reduced


def test_final_emission_retains_outer_file_line_column_and_scope(compiled):
    original, _, _, _, outer, _ = compiled
    definitions = re.compile(r'^  !(\d+) = (.*)$', re.M)
    before, after = dict(definitions.findall(original)), dict(definitions.findall(outer))
    old_body = original.split('body:             |', 1)[1]
    new_body = outer.split('body:             |', 1)[1]
    old_locations = re.findall(r'debug-location !(\d+)', '\n'.join(line for line in old_body.splitlines() if not line.lstrip().startswith('DBG_')))
    new_locations = re.findall(r'debug-location !(\d+)', '\n'.join(line for line in new_body.splitlines() if not line.lstrip().startswith('DBG_')))
    assert old_locations and len(old_locations) == len(new_locations)
    assert any('inlinedAt:' in before[n] for n in old_locations)
    for old, new in zip(old_locations, new_locations):
        value = before[old]
        while match := re.search(r'inlinedAt: !(\d+)', value):
            value = before[match[1]]
        assert after[new] == value
    assert outer.count('!DILocation(') < original.count('!DILocation(')


def test_measurement_removes_tracking_without_changing_final_locations(compiled):
    original, reduced, _, _, outer, _ = compiled
    assert 'debug-location !' in original and 'debug-location !' in outer
    assert 'debug-location !' not in reduced
    assert '!llvm.dbg.cu =' in original and '!llvm.dbg.cu =' not in reduced
    assert '!DILocalVariable(' in original and '!DILocalVariable(' not in reduced
    assert '!llvm.loop !' in original and '!llvm.loop !' in reduced
    assert 'llvm.loop.mustprogress' in original and 'llvm.loop.mustprogress' in reduced
    assert not re.search(r'\s!dbg !\d+', reduced)
    assert not re.search(r'^\s*DBG_', reduced, re.M)
    assert not re.search(r'\bcall\b.*@llvm\.dbg\.', reduced)


def test_measurement_retains_ordinary_calls_with_debug_names_in_quoted_assembly():
    line = '  call void asm sideeffect "@llvm.dbg.value(); debug-location !123", ""()'
    text = '--- |\n' + line + '\n...\n'
    assert line in frame_measurement_mir(text)


def test_measurement_removes_nested_inline_locations_and_keeps_memory_operands(compiled):
    outer = compiled[4]
    line = next(line for line in outer.splitlines()
                if 'debug-location !' in line and ' :: ' in line
                and not line.lstrip().startswith('DBG_'))
    nested = ('debug-location !DILocation(line: 1, column: 2, scope: !175, '
              'inlinedAt: !DILocation(line: 3, column: 4, scope: !175))')
    changed = outer.replace(line, re.sub(r'debug-location !\d+', nested, line), 1)
    assert frame_measurement_mir(changed) == frame_measurement_mir(outer)
