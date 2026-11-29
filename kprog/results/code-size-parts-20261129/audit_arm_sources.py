"""Measure ARM ABI sites in retained P, distinct from installed post-LTO code."""
from pathlib import Path
import collections
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BASE = Path('/workspaces/kprog-raw/arm64-spark-objects-20261129/root.run9-20261129/artifacts/user/native-bpf/arm64')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(path, symbol, out, label):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        matches = [s for s in elf.get_section_by_name('.symtab').iter_symbols()
                   if s.name == symbol and s['st_info']['type'] == 'STT_FUNC']
        assert len(matches) == 1
        function = matches[0]
        start, size = function['st_value'], function['st_size']
        body = elf.get_section(function['st_shndx']).data()[start:start + size]
    command = ['llvm-objdump-18', '-d', '--disassemble-symbols=' + symbol, str(path)]
    result = subprocess.run(command, text=True, capture_output=True)
    with (out / (label + '.dis')).open('x') as stream:
        stream.write(result.stdout)
    with (out / (label + '.stderr')).open('x') as stream:
        stream.write(result.stderr)
    result.check_returncode()
    pairs, saves, restores = [], collections.Counter(), collections.Counter()
    for offset in range(0, len(body), 4):
        word = int.from_bytes(body[offset:offset + 4], 'little')
        # Exactly the common linker's A64 stack-pair decoder and eligibility.
        if word & 0x7c000000 != 0x28000000 or word & 0xc0000000 != 0x80000000:
            continue
        if (word >> 5) & 31 != 31:
            continue
        load, rt, rt2 = bool(word & (1 << 22)), word & 31, (word >> 10) & 31
        regs = [rt, rt2]
        selected = all(reg in (19, 20, 21, 22, 30) for reg in regs) and any(19 <= reg <= 22 for reg in regs)
        mode = (word >> 23) & 3
        imm = (word >> 15) & 127
        imm = (imm - 128 if imm >= 64 else imm) * 8
        pairs.append(dict(offset=offset, address=start + offset, word=f'{word:08x}',
                          load=load, registers=regs, addressing_mode=mode,
                          stack_offset=imm, selected_by_common_strip=selected,
                          architectural_stack_pair=word & 0x3e000000 == 0x28000000))
        if selected:
            for reg in regs:
                if 19 <= reg <= 22:
                    (restores if load else saves)[reg] += 1
    eligible = all((saves[reg] == 0 and restores[reg] == 0) or
                   (saves[reg] == 1 and restores[reg] > 0) for reg in range(19, 23))
    predicted = [p for p in pairs if p['selected_by_common_strip']] if eligible else []
    real_pairs = [p for p in pairs if p['architectural_stack_pair']]
    pair_addresses = {p['address'] for p in real_pairs}
    mentions = collections.Counter()
    for line in result.stdout.splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s+[0-9a-f]{8}\s+\t(.*)$', line)
        if match and int(match[1], 16) not in pair_addresses:
            for reg in re.findall(r'\b[wx](19|2[0-8])\b', match[2]):
                mentions[int(reg)] += 1
    return dict(path=str(path), source_sha256=digest(path), symbol=symbol, source_address=start,
                source_bytes=size, body_sha256=hashlib.sha256(body).hexdigest(),
                command=command, common_decoder_candidates=pairs, architectural_stack_pairs=real_pairs,
                strip_counts=dict(saves=saves, restores=restores),
                common_strip_eligible=eligible, predicted_nop_sites=predicted,
                predicted_nop_bytes=4 * len(predicted),
                predicted_non_pair_nop_sites=[p for p in predicted if not p['architectural_stack_pair']],
                retained_stack_pair_bytes=4 * sum(p not in predicted for p in real_pairs),
                register_mentions_outside_stack_pairs=dict(mentions),
                limit='Original retained P before possible frozen-IR re-emission; predicted NOPs are source-rule observations, not installed byte measurements or bytes proven removable.')


def main():
    os.sched_setaffinity(0, {16, 18})
    stage = sys.argv[1]
    out = HERE / stage
    out.mkdir(exist_ok=False)
    kernel = ROOT / 'vendor/linux-framework/arch/arm64/net/bpf_jit_comp.c'
    linker = ROOT / 'kprog/x86/native_lab/native_link/src/main.rs'
    text = kernel.read_text()
    push = text.split('if (ctx->native || ctx->prog->aux->exception_boundary) {', 1)[1].split('} else {', 1)[0]
    pop = text.split('if (ctx->native || aux->exception_boundary || aux->exception_cb) {', 1)[1].split('} else {', 1)[0]
    save_count, restore_count = push.count('emit(A64_PUSH('), pop.count('emit(A64_POP(')
    assert save_count == restore_count == 5
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        kernel_source=dict(path=str(kernel.relative_to(ROOT)), sha256=digest(kernel),
            commit=subprocess.check_output(['git', '-C', 'vendor/linux-framework', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            native_save_instructions=save_count, native_restore_instructions=restore_count,
            native_pair_instruction_bytes=4 * (save_count + restore_count), native_save_area_bytes=80),
        linker_source=dict(path=str(linker.relative_to(ROOT)), sha256=digest(linker),
            tail_call_contract='Native tail lowering resets SP to X26-80 and restores all five register pairs; standalone frame shrinking would violate that coupled layout.'),
        programs=[inspect(BASE / 'tracee/tracee.native.o', 'tracepoint__raw_syscalls__sys_exit', out, 'tracee-raw-exit'),
                  inspect(BASE / 'tetragon/bpf_generic_tracepoint_v61.native.o', 'generic_tracepoint_event', out, 'tetragon-tracepoint')],
        limits=['No installed ARM instruction dump is present; these are static-P and source observations.',
                'A register absent from this P body can still be used by its wrapper or later LTO result; mention counts do not prove a save dead.',
                'Kernel native frame and linker tail cleanup form one ABI; exception/private-stack and register restoration obligations require a common audit.',
                'No production, guest, image, compiler flag, kernel or benchmark change.'])
    with (HERE / (stage + '.json')).open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    lines = ['# ARM source-level ABI observations', '',
        'Static retained run9 P only; not a partition of installed native bytes.', '',
        '| P entry | P bytes | Stack-pair instructions | Predicted NOP bytes under common strip rule | Retained pair bytes |',
        '|---|---:|---:|---:|---:|']
    for p in result['programs']:
        lines.append(f'| {p["symbol"]} | {p["source_bytes"]} | {len(p["architectural_stack_pairs"])} | {p["predicted_nop_bytes"]} | {p["retained_stack_pair_bytes"]} |')
    lines += ['', 'Kernel native wrapper: five STP plus five LDP =40instruction bytes and80bytes of stack slots. Tail-call lowering explicitly consumes that80byte layout. No isolated save reduction is inferred safe.', '']
    with (HERE / (stage + '.md')).open('x') as stream:
        stream.write('\n'.join(lines))
    print(json.dumps([dict(symbol=p['symbol'], bytes=p['source_bytes'], predicted_nop_bytes=p['predicted_nop_bytes'], retained_pair_bytes=p['retained_stack_pair_bytes']) for p in result['programs']]), flush=True)


if __name__ == '__main__':
    main()
