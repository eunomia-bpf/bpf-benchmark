"""Fresh x86-64 generation adapter for the kernel-backed trusted service."""
from __future__ import annotations
import hashlib
import importlib.util
import json
import os
import re
import shutil
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kprog"))
from trusted_generation import context_kind, declarations, validate_native, native_map_label, packet_bounds_compiler
from kernel_function_abi import describe as kernel_functions
from verifier_shaping import shape_program, x86_affine_ranges, x86_range_identity_declarations
sys.path.insert(0, str(ROOT / "kprog/x86/micro-prog"))
from inline_array import lookup_source, dynamic_lookup_source
from inline_scalar import pid_source

_SPEC = importlib.util.spec_from_file_location("kprog_x86_trusted_generator",
    ROOT / "kprog/x86/micro-prog/generate_micro_sim_proofs.py")
gen = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = gen
_SPEC.loader.exec_module(gen)


# Generated functions can exhaust memory in Clang's warning CFG analysis
# before code generation. -w skips that diagnostic-only analysis; syntax
# errors and the optimization/code-generation flags remain unchanged.
# B is analyzed, never executed. O1 avoids the superlinear O3/GVN compile on
# large dispatchers. Keep -g: g0/line-tables omit the BTF map extern types that
# libbpf needs to open B. Final native LTO has its independent O3 below.
COMPILE_FLAGS = ["-w", "-g", "-O1", "-mcpu=v4", "-target", "bpf",
                 "-mllvm", "-bpf-stack-size=4096", "-D__TARGET_ARCH_x86",
                 "-I", ROOT / "vendor/libbpf/include/uapi", "-I", ROOT / "vendor/libbpf/src",
                 "-I", "/usr/include/x86_64-linux-gnu"]
# Clang gives a translation unit 2^31 bytes of source-location space and each
# macro expansion takes a share of it, so the instruction statements of a large
# B exhaust it while their expanded text stays far smaller. B is therefore
# preprocessed in pieces of whole instructions, each behind the same preamble
# (every directive of B sits in the preamble), and the joined token stream is
# compiled as one translation unit with the same compiler and flags.
INSTRUCTION_LABEL = re.compile(r"x86_l_[0-9a-f]+:")
PIECE_SOURCE_BYTES = 1 << 18
PIECE_MARK = "#pragma kprog_preprocessed_piece"


def preprocess_simulator(clang, source: Path, run, *, copy_tag_storage=False,
                         tag_word_storage=False, scalar_cell_storage=False) -> Path:
    lines = source.read_text().split("\n")
    first = next(i for i, line in enumerate(lines) if INSTRUCTION_LABEL.fullmatch(line))
    bounds, start, size = [], first, 0
    for index in range(first, len(lines)):
        if index > start and size >= PIECE_SOURCE_BYTES and INSTRUCTION_LABEL.fullmatch(lines[index]):
            bounds.append((start, index))
            start, size = index, 0
        size += len(lines[index]) + 1
    bounds.append((start, len(lines)))
    location = json.dumps(str(source))
    preamble = "#line 1 " + location + "\n" + "\n".join(lines[:first]) + "\n"
    if copy_tag_storage:
        preamble = "#define KPROG_X86_COPY_TAG_STORAGE 1\n" + preamble
    if tag_word_storage:
        preamble = "#define KPROG_X86_TAG_WORD_STORAGE 1\n" + preamble
    if scalar_cell_storage:
        preamble = "#define KPROG_X86_SCALAR_CELL_STORAGE 1\n" + preamble
    preprocessed = source.with_suffix(".i")
    # Keep one expanded piece live, rather than every piece plus a joined copy.
    # In particular, the parent must not retain the full B while clang optimizes it.
    with preprocessed.open("w") as joined:
        for number, (start, end) in enumerate(bounds):
            piece = source.with_name(f"{source.stem}.piece{number}.c")
            piece.write_text(preamble + PIECE_MARK + "\n" + f"#line {start + 1} {location}\n"
                             + "\n".join(lines[start:end]) + "\n")
            expanded = piece.with_suffix(".i")
            run([clang, *COMPILE_FLAGS, "-E", piece, "-o", expanded])
            head, body = expanded.read_text().split(PIECE_MARK + "\n")
            if number == 0:
                joined.write(head)
            joined.write(body)
            expanded.unlink()
            piece.unlink()
    return preprocessed


def compile_simulator(clang, source: Path, obj: Path, run, *, bounds_compiler=None) -> None:
    choices = []
    # Choose private metadata storage by its compiled frame, keeping fitting B.
    layouts = [(False, False, False), (True, False, False), (False, True, False)]
    if 'KPROG_X86_SCALAR_CELL_STORAGE' in source.read_text():
        layouts.append((False, True, True))
    for copy_tag_storage, tag_word_storage, scalar_cell_storage in layouts:
        preprocessed = preprocess_simulator(clang, source, run,
            copy_tag_storage=copy_tag_storage, tag_word_storage=tag_word_storage,
            scalar_cell_storage=scalar_cell_storage)
        initial = source.with_suffix('.bounds-input.bc')
        run([clang, *COMPILE_FLAGS, '-emit-llvm', '-c', preprocessed, '-o', initial])
        compile_simulator_from_frontend(clang, source, obj, run,
            frontend=initial, bounds_compiler=bounds_compiler or packet_bounds_compiler())
        frame = source.with_suffix('.frame.mir')
        run(['llc-18', '-O1', '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096',
             '-start-before=prologepilog', '-stop-after=prologepilog',
             source.with_suffix('.packed.mir'), '-o', frame])
        sizes = list(map(int, re.findall(r'^  stackSize: +(\d+)$', frame.read_text(), re.M)))
        frame.unlink()
        if not sizes:
            raise ValueError('Missing x86 machine frame sizes')
        choice = dict(copy_tag_storage=copy_tag_storage,
                      tag_word_storage=tag_word_storage, frames=sizes)
        if scalar_cell_storage:
            choice['scalar_cell_storage'] = True
        choices.append(choice)
        source.with_suffix('.frame-choice.json').write_text(json.dumps(choices))
        if max(sizes) <= 512 or (copy_tag_storage, tag_word_storage, scalar_cell_storage) == layouts[-1]:
            break


def compile_simulator_from_frontend(clang, source: Path, obj: Path, run, *,
                                    frontend: Path, bounds_compiler) -> None:
    """Continue the normal pipeline from its completed optimized LLVM stage."""
    shape_program(clang, source, frontend, obj, run, arch='x86',
                  flags=COMPILE_FLAGS, bounds_compiler=bounds_compiler)


def specialize(native_bytes: bytes, entry_symbol: str, metadata: dict,
               output_dir: Path, native_link: Path, *, kernel_btf='/sys/kernel/btf/vmlinux', bounds_compiler=None) -> dict:
    validate_native(native_bytes, entry_symbol, "EM_X86_64")
    declarations(metadata)
    kind = context_kind(metadata["prog_type"])
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, mode=0o700)
    native = output_dir / "request.native.o"
    native.write_bytes(native_bytes)
    name = "trusted_x86"
    proof = output_dir / (name + ".proof.o")

    def run(command):
        command = [str(x) for x in command]
        result = subprocess.run(command, text=True, capture_output=True)
        with (output_dir / "commands.jsonl").open("a") as log:
            log.write(json.dumps(dict(command=command, returncode=result.returncode,
                                     stdout=result.stdout, stderr=result.stderr)) + "\n")
        result.check_returncode()

    run([native_link, "--input", native, "--symbol", entry_symbol,
         "--mode", "proof", "--preserve-entry-abi", "--output", proof])
    instructions, functions, exit_addr, rodata = gen.parse_native_linked_program(name, output_dir)
    source = output_dir / (name + ".bpf.c")
    functions_abi = kernel_functions(native_bytes, {m['name'] for m in metadata['maps']}, kernel_btf) \
        if metadata.get('kernel_kfunc_context', False) else {}
    (output_dir / 'kernel-functions.json').write_text(json.dumps(functions_abi, indent=2) + '\n')
    text = gen.render_program(name, instructions, functions, kind=kind,
        exit_addr=exit_addr, rodata16=rodata, program_section=metadata["section"],
        trusted_map_bindings=[dict(native_symbol=m["name"], value_offset=m.get("value_offset")) for m in metadata["maps"]],
        kernel_functions=functions_abi)
    # The native perf-event context has a regs pointer where the public
    # context embeds register values. The cast keeps the same address;
    # helpers retain the public type and native loads use the kernel type.
    if metadata["prog_type"] == 7:
        text = text.replace('X86_SIM_ENTRY_RAW(ctx);',
            'X86_SIM_ENTRY_RAW(ctx);\n'
            '    void *__x86_native_perf_ctx = bpf_cast_to_kern_ctx(ctx);', 1)
        text = 'extern void *bpf_cast_to_kern_ctx(void *) __attribute__((section(".ksyms")));\n' + text
        text = text.replace("X86_SIM_L_CTX_FIXED_LOAD(ctx,",
                            "X86_SIM_L_CTX_FIXED_LOAD(__x86_native_perf_ctx,")
    text = x86_affine_ranges(text, [instructions, *functions.values()], isa=gen, rodata_blobs=rodata)
    text = text.replace('#include "../x86_sim_local_bpf.h"',
                        '#include ' + json.dumps(str(ROOT / "kprog/x86/x86_sim_local_bpf.h")))
    marker = chr(10) + 'x86_l_'
    text = text.replace(marker, chr(10) + chr(10).join(x86_range_identity_declarations()) + 'x86_l_', 1)
    source.write_text(text)
    obj = output_dir / (name + ".bpf.o")
    # The stock wrapper supplies the input representation used by B.
    clang = os.environ.get("CLANG") or str(ROOT / "kprog/stock-path/bin/clang")
    compile_simulator(clang, source, obj, run, bounds_compiler=bounds_compiler)
    result = dict(native_object=str(native), native_proof_object=str(proof),
        simulator_object=str(obj), simulator_program=name + "_x86_sim_xdp",
        simulator_source=str(source), simulator_preprocessed=str(source.with_suffix('.i')),
        context_kind=kind, symbol=entry_symbol, native_sha256=hashlib.sha256(native_bytes).hexdigest(),
        maps=metadata['maps'], kernel_btf=str(kernel_btf))
    # This is the same frontend IR that produced B, before B-only bounds
    # lowering. Retain its binding so native LTO need not recompile the C.
    initial = source.with_suffix('.bounds-input.bc')
    result['simulator_frontend'] = dict(path=str(initial),
        source_sha256=hashlib.sha256(source.with_suffix('.i').read_bytes()).hexdigest(),
        ir_sha256=hashlib.sha256(initial.read_bytes()).hexdigest())
    (output_dir / "artifacts.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def compile_checked_simulator(artifacts: dict, native_link: Path, compiler: Path, *,
                              context_compiler=None, public_layout=None, physical_layout=None) -> dict:
    """Called by the service only after the stock verifier accepts B."""
    source = Path(artifacts['simulator_preprocessed'])
    copied = source.with_name('checked-simulator.i')
    shutil.copyfile(source, copied)
    directory = source.parent

    def run(command):
        result = subprocess.run([str(x) for x in command], text=True, capture_output=True)
        with (directory/'native-commands.jsonl').open('a') as log:
            log.write(json.dumps(dict(command=[str(x) for x in command], returncode=result.returncode,
                                      stdout=result.stdout, stderr=result.stderr))+'\n')
        result.check_returncode()
        return result.stdout

    clang = os.environ.get('CLANG') or str(ROOT / 'kprog/stock-path/bin/clang')
    ir, lowered = directory/'checked-simulator.bc', directory/'checked-simulator.native.bc'
    native, proof = directory/'checked-simulator.native.o', directory/'checked-simulator.proof.o'
    frontend = artifacts.get('simulator_frontend')
    if frontend:
        # A stale/mutated cache cannot change the source selected by verification.
        if hashlib.sha256(copied.read_bytes()).hexdigest() != frontend['source_sha256']:
            raise ValueError('checked simulator source differs from the B frontend')
        shutil.copyfile(frontend['path'], ir)
        if hashlib.sha256(ir.read_bytes()).hexdigest() != frontend['ir_sha256']:
            raise ValueError('checked simulator B frontend IR content changed')
        (directory/'frontend-ir-reuse.json').write_text(json.dumps(frontend, indent=2)+chr(10))
    else:
        run([clang, *COMPILE_FLAGS, '-emit-llvm', '-c', copied, '-o', ir])
    arrays = [native_map_label(m['name']) for m in artifacts['maps']
              if m['map_type'] == 2 and m.get('value_offset') is None]
    percpu_arrays = [native_map_label(m['name']) for m in artifacts['maps']
                     if m['map_type'] == 6 and m.get('value_offset') is None]
    lpms = [(native_map_label(m['name']), m['key_size']) for m in artifacts['maps']
            if m['map_type'] == 11 and m.get('value_offset') is None]
    hashes = [(native_map_label(m['name']), m['key_size']) for m in artifacts['maps']
              if m['map_type'] == 1 and m.get('value_offset') is None]
    helper_list = directory/'checked-simulator.helpers.txt'
    # This is the installed tool's C lookup hook. The emitted C body selects
    # exact LPM/plain-HASH identities alongside ARRAY; B retains helper 1.
    run([compiler, ir, '-o', lowered, '--helper-list', helper_list,
         *[arg for name in arrays + percpu_arrays + [name for name, _ in lpms + hashes] for arg in ('--array-map', name)]])
    helpers = helper_list.read_text().splitlines()
    undefined = set(run(['llvm-nm-18', '-u', '-j', lowered]).splitlines())
    helper_sources = []
    helper_irs = []
    if helpers or artifacts['maps']:
        helper = directory/'checked-simulator.helpers.c'
        text = lookup_source(artifacts['kernel_btf'], lpms, hashes, percpu_arrays) if artifacts['maps'] or '__kprog_array_lookup' in helpers else ''
        if artifacts['maps']:
            text += dynamic_lookup_source(artifacts['kernel_btf'])
        if any(name.startswith('__kprog_probe_read_') for name in helpers):
            text += '#include ' + json.dumps(str(ROOT/'kprog/x86/micro-prog/inline_probe.c')) + '\n'
        helper.write_text(text)
        helper_sources.append(helper)
    if 'bpf_get_current_pid_tgid' in undefined:
        pid_helper = directory/'checked-simulator.pid.c'
        pid_helper.write_text(pid_source(artifacts['kernel_btf']))
        helper_sources.append(pid_helper)
    for helper in helper_sources:
        helper_ir = helper.with_suffix('.bc')
        run([clang, '-target', 'x86_64-linux-gnu', '-O3', '-march=native',
             '-foptimize-sibling-calls', '-fomit-frame-pointer', '-mno-red-zone',
             '-mgeneral-regs-only', '-fno-stack-protector', '-fno-asynchronous-unwind-tables',
             '-fno-unwind-tables', '-emit-llvm', '-c', helper, '-o', helper_ir])
        helper_irs.append(helper_ir)
    if helper_irs:
        linked = directory/'checked-simulator.linked.bc'
        run(['llvm-link-18', lowered, *helper_irs, '-o', linked])
        lowered = linked
    if artifacts['context_kind'] != 'raw':
        if not context_compiler or not public_layout or not physical_layout:
            raise ValueError('packet simulator native compilation requires target context compiler/layouts')
        context_ir = directory/'checked-simulator.context.bc'
        run([context_compiler, lowered, '--public-layout', public_layout,
             '--physical-layout', physical_layout, '-o', context_ir])
        lowered = context_ir
    # -fno-jump-tables is a driver flag: compiling a .bc never sees it, and
    # clang -O3 over the linked module regenerates the width switch of
    # kprog_x86_mem_load_fixed_into as an in-text jump table (movslq/addq/jmpq),
    # which native-link refuses as an indirect branch. The attribute survives
    # the compile, so it is written onto every function the linker can reach.
    # -force-attribute takes enum attributes only; string ones go through the
    # CSV form (llvm/lib/Transforms/IPO/ForceFunctionAttrs.cpp).
    functions = [line.split()[-1] for line in
                 run(['llvm-nm-18', '--defined-only', lowered]).splitlines()
                 if len(line.split()) == 3 and line.split()[1] in ('T', 't')]
    attributes = directory/'checked-simulator.attributes.csv'
    attributes.write_text(''.join(f'{name},no-jump-tables=true\n' for name in functions))
    run([clang, '-target', 'x86_64-linux-gnu', '-O3', '-march=native',
         '-foptimize-sibling-calls', '-fomit-frame-pointer', '-mno-red-zone',
         '-mllvm', '-x86-cmov-converter-force-all',
         '-mllvm', '-force-attribute=noredzone',
         '-mllvm', f'-forceattrs-csv-path={attributes}',
         '-mgeneral-regs-only', '-fno-stack-protector', '-fno-asynchronous-unwind-tables',
         '-fno-unwind-tables',
         '-c', lowered, '-o', native])
    run([native_link, '--input', native, '--symbol', artifacts['simulator_program'],
         '--mode', 'proof', '--preserve-entry-abi', '--output', proof])
    result = dict(artifacts, native_object=str(native), native_proof_object=str(proof),
                  symbol=artifacts['simulator_program'])
    (directory/'checked-simulator.json').write_text(json.dumps(dict(
        source=str(source), copied_source=str(copied),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        copied_source_sha256=hashlib.sha256(copied.read_bytes()).hexdigest(),
        executable_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
        context_layouts={str(p):hashlib.sha256(Path(p).read_bytes()).hexdigest()
                         for p in (public_layout, physical_layout) if p is not None},
        artifacts=result), indent=2)+'\n')
    return result
