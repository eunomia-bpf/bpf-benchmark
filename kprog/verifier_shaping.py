"""Shape specialized LLVM IR and its private frame for stock BPF checking.

The ISA adapters supply their existing frontend flags. Native compilation
continues to consume the original frontend, before these B-only passes.
"""
from pathlib import Path
import json
import shutil
import sys

from trusted_generation import packet_bounds_compiler
from x86.whole_word_spills import prefer_loop_exit_fallthrough

ROOT = Path(__file__).resolve().parents[1]


def memory_map_bindings(bindings, *, arch):
    """Carry each native map's existing identity and direct-value base into B."""
    from trusted_generation import elf_symbol, c_symbol_aliases

    names = set()
    for binding in bindings:
        symbol, offset = binding['native_symbol'], binding['value_offset']
        if arch == 'x86':
            if elf_symbol(symbol) in names:
                raise ValueError('invalid/duplicate trusted native map symbol')
            if offset is not None and (type(offset) is not int or not 0 <= offset <= 0xffffffff):
                raise ValueError('trusted map value offset must be null or u32')
        names.add(symbol)
    idents = c_symbol_aliases([b['native_symbol'] for b in bindings],
                             f'__{arch}_trusted_map_') if bindings else {}
    # The bound extern already includes the capsule's direct-value base;
    # relocations remain relative to it, so do not add that base a second time.
    pointers = {b['native_symbol']: (b['value_offset'] is not None, idents[b['native_symbol']])
                for b in bindings}
    return names, idents, pointers


def memory_map_declarations(names, idents, referenced, *, arch):
    """Declare only the map identities referenced by the native instruction stream."""
    from trusted_generation import native_map_label

    lines = []
    for symbol in sorted(names & referenced):
        ident = idents[symbol]
        label = native_map_label(symbol) if arch == 'x86' else symbol
        alias = '' if ident == label else ' __asm__(' + json.dumps(label) + ')'
        lines.append(f'extern __u8 {ident}[]{alias} __ksym;')
    return lines


def readonly_load_declarations(objects: list[tuple[str, bytes]]) -> list[str]:
    """Represent immutable native bytes as finite C values at their exact offsets.

    The compile-time base choice preserves object identity. Each unrepresented
    address or access width retains the ordinary memory operation.
    """
    lines = []
    for name, data in objects:
        lines.extend([
            f"static __always_inline __u64 {name}_value(__u64 offset, __u8 width)",
            "{", "\tswitch (width) {",
        ])
        for width in (1, 2, 4, 8):
            lines.append(f"\tcase {width}: switch (offset) {{")
            for offset in range(len(data) - width + 1):
                lines.extend([
                    f"\tcase {offset}: {{",
                    "\t\t__u64 value = 0;",
                    f"\t\tKPROG_C_COPY_BYTES(&value, {name} + {offset}, {width});",
                    '\t\tKPROG_C_VALUE_BARRIER_VAR(value);',
                    "\t\treturn value;", "\t}",
                ])
            lines.append("\t} break;")
        lines.extend([
            "\t}",
            f"\treturn KPROG_X86_MEM_LOAD((const __u8 *){name} + offset, width);",
            "}", "",
        ])
    if objects:
        lines.extend([
            "#define X86_SIM_L_NATIVE_DATA_LOAD_DECL(RESULT, BASE, OFF, WIDTH) \\",
            "   const void *__x86_ro_base = (BASE); __u64 __x86_ro_off = (OFF); \\",
            "   __u8 __x86_ro_width = (WIDTH); __u64 RESULT; \\",
        ])
        for name, _ in objects:
            lines.extend([
                "   if (__builtin_constant_p((__u64)(long)__x86_ro_base - "
                f"(__u64)(long){name})) \\",
                f"       RESULT = {name}_value("
                f"(__u64)(long)__x86_ro_base - (__u64)(long){name} + "
                "__x86_ro_off, __x86_ro_width); else \\",
            ])
        lines.extend([
            "       RESULT = KPROG_X86_MEM_LOAD("
            "KPROG_PTR_ADD64_BITS(__x86_ro_base, __x86_ro_off), __x86_ro_width);",
            "#define X86_SIM_L_NATIVE_DATA_LOAD_INTO(OUTPUT, BASE, OFF, WIDTH) \\",
            "   do { X86_SIM_L_NATIVE_DATA_LOAD_DECL(__x86_ro_into, BASE, OFF, WIDTH) \\",
            "        (OUTPUT) = __x86_ro_into; } while (0)",
            "#undef X86_SIM_L_NATIVE_DATA_LOAD",
            "#define X86_SIM_L_NATIVE_DATA_LOAD(BASE, OFF, WIDTH) \\",
            "   ({ X86_SIM_L_NATIVE_DATA_LOAD_DECL(__x86_ro_value, BASE, OFF, WIDTH) \\",
            "      __x86_ro_value; })", "",
        ])
    return lines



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
