"""Shape specialized LLVM IR and its private frame for stock BPF checking.

The ISA adapters supply their existing frontend flags. Native compilation
continues to consume the original frontend, before these B-only passes.
"""
from pathlib import Path
import shutil
import sys

from trusted_generation import packet_bounds_compiler
from x86.whole_word_spills import prefer_loop_exit_fallthrough

ROOT = Path(__file__).resolve().parents[1]


def memory_access_typing(frontend, lowered, run, *, arch, bounds_compiler=None):
    command = [bounds_compiler or packet_bounds_compiler(), frontend, '-o', lowered]
    if arch == 'arm64':
        command.extend(['--stack-arena', 'union.anon'])
    run(command)


def frame_allocation(clang, source, lowered, obj, run, *, arch, flags,
                     compiler_state=None):
    def tool(command, output):
        if compiler_state is None:
            run(command)
        else:
            run([sys.executable, ROOT / 'kprog/trusted_compile.py', 'exec',
                 '--state', compiler_state, '--output', output, '--', *command])

    before = source.with_suffix('.before.mir')
    tool([clang, *flags, '-c', lowered, '-mllvm',
          '-stop-before=prologepilog', '-o', before], before)
    changes = []
    if arch == 'x86':
        shaped = source.with_suffix('.packed.mir')
        run([sys.executable, ROOT / 'kprog/x86/whole_word_spills.py', before, shaped])
        backend = ['-O1']
    else:
        shaped = source.with_suffix('.ordered.mir')
        documents = before.read_text().split('\n---\n')
        for index, document in enumerate(documents):
            if 'body:             |' not in document:
                continue
            documents[index], layout = prefer_loop_exit_fallthrough(document)
            if layout:
                changes.append(dict(document=index, loop_exit_layout=layout))
        shaped.write_text('\n---\n'.join(documents))
        backend = ['-O2']
    llc = shutil.which('llc-18') or str(ROOT / 'llc-18')
    if compiler_state is not None:
        llc = 'llc-18'
    command = [llc, *backend, '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096']
    if arch == 'arm64':
        command.append('-basic-block-sections=labels')
    tool([*command, '-start-before=prologepilog', '-filetype=obj', shaped, '-o', obj], obj)
    return changes


def shape_program(clang, source, frontend, obj, run, *, arch, flags,
                  bounds_compiler=None, compiler_state=None):
    """Run memory typing followed by the existing ISA frame representation."""
    if arch not in {'x86', 'arm64'}:
        raise ValueError(f'unknown simulator architecture: {arch}')
    lowered = source.with_suffix('.bounds.bc')
    memory_access_typing(frontend, lowered, run, arch=arch,
                         bounds_compiler=bounds_compiler)
    return frame_allocation(clang, source, lowered, obj, run, arch=arch,
                            flags=flags, compiler_state=compiler_state)
