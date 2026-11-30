#!/usr/bin/env python3
"""Replay a recorded ARM headlen/packet-read slice through the stock verifier."""
from collections import OrderedDict
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "kprog/arm64/micro-prog"))
spec = importlib.util.spec_from_file_location("arm_guard_generator", ROOT / "kprog/arm64/micro-prog/generate_micro_sim_proofs.py")
gen = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = gen
spec.loader.exec_module(gen)
raw = Path("/workspaces/kprog-raw/perf/arm64-offstack-20261130/check4-entry-headlen-20261130")
scratch = Path("/var/tmp/kprog-tmp/perf/check4-entry-headlen-20261130")
if sys.argv[1:] == ["--matcher-only"]:
    raw = Path("/workspaces/kprog-raw/perf/arm64-offstack-20261130/entry-headlen-source-review-20261130")
raw.mkdir(parents=True, exist_ok=True)
scratch.mkdir(parents=True, exist_ok=True)
source = scratch / "trusted_arm64.bpf.c"
obj = scratch / "trusted_arm64.bpf.o"
native = ROOT / "vendor/build/native-bpf/arm64/stage/cilium/bpf_lxc.native.o"
command = ["aarch64-linux-gnu-objdump", "-dr", "--disassemble=tail_handle_arp", str(native)]
if sys.argv[1:] == ["--matcher-only"]:
    # Keep the recorded semantic fixture stable while the ordinary ARM stage
    # is rebuilt. The corpus admission below inspects the current stage.
    fixture = Path("/workspaces/kprog-raw/perf/arm64-offstack-20261130/check4-entry-headlen-20261130/entry-headlen-replay.tar.gz")
    with tarfile.open(fixture) as saved:
        members = [m for m in saved if m.name.endswith("/native-arp.disassembly")]
        assert len(members) == 1
        disassembly = saved.extractfile(members[0]).read().decode()
else:
    disassembly = subprocess.check_output(command, text=True)
(raw / "native-arp.disassembly").write_text(disassembly)
actual = {i.addr: i for i in gen.parse_flat_instructions(disassembly)}
# Preserve the actual load pair, subtraction, compare, branch, data load and
# packet read. Return directly after that read; omit unrelated config/maps,
# later packet writes and helpers. This is a diagnostic slice, not the full P.
slice_insns = [actual[a] for a in [0x88dc, 0x88e0, 0x88e4, 0x88e8, 0x88ec]]
slice_insns += [replace(actual[0x88fc], addr=0x88f0)]
slice_insns += [actual[a] for a in [0x8900, 0x8904]]
slice_insns += [
    gen.NativeInsn(0x8908, "mov", ("w0", "w9"), "mov w0, w9"),
    replace(actual[0x88fc], addr=0x890c),
]
incoming = {0x8900}
recognize = gen.entry_skb_headlen_branch
expected = (0x88e8, 42, True, 0x8900, "ARM64_X8")
assert recognize(slice_insns, incoming) == expected
checks = {"actual_recorded_guard": True}
actual_prefix = [actual[a] for a in sorted(actual) if a <= 0x8904]
assert recognize(actual_prefix, set()) == expected
checks["full_actual_entry_prefix"] = True
def rejected(name, insns, edges=incoming):
    assert recognize(insns, edges) is None, name
    checks[name] = True

rejected("alternate_entry_before_load", slice_insns, incoming | {0x88dc})
rejected("alternate_entry_after_load", slice_insns, incoming | {0x88e0})
rejected("alternate_entry_at_compare", slice_insns, incoming | {0x88e4})
rejected("alternate_entry_at_branch", slice_insns, incoming | {0x88e8})
rejected("changed_context_register", [gen.NativeInsn(0x88d8, "mov", ("x0", "x1"), "mov x0, x1"), *slice_insns])
for op, operands in [
    ("mov", ("sp", "x0")),
    ("sub", ("sp", "x0", "#0x50")),
    ("sub", ("sp", "sp", "x0")),
    ("add", ("sp", "sp", "x0")),
]:
    redirected = gen.NativeInsn(0x88d4, op, operands, op + " " + ", ".join(operands))
    store = gen.NativeInsn(0x88d8, "str", ("w1", "[sp, #112]"), "str w1, [sp, #112]")
    rejected("stack_context_alias_" + op + "_" + "_".join(operands), [redirected, store, *slice_insns])
rejected("context_write_before_guard", [gen.NativeInsn(0x88d8, "str", ("w1", "[x0, #112]"), "str w1, [x0, #112]"), *slice_insns])
rejected("helper_before_guard", [gen.NativeInsn(0x88d8, "bl", ("0x9000",), "bl 0x9000", "bpf_skb_pull_data"), *slice_insns])
rejected("intervening_conditional_branch", [gen.NativeInsn(0x88d8, "b.eq", ("0x8900",), "b.eq 0x8900"), *slice_insns])
for name, pos, change in [
    ("wrong_context_base", 0, {"operands": ("w8", "w9", "[x1, #112]")}),
    ("wrong_field_offset", 0, {"operands": ("w8", "w9", "[x0, #116]")}),
    ("load_writeback", 0, {"operands": ("w8", "w9", "[x0, #112]!")}),
    ("wide_field_pair", 0, {"operands": ("x8", "x9", "[x0, #112]")}),
    ("reversed_subtraction", 1, {"operands": ("w8", "w9", "w8")}),
    ("wrong_compare_register", 2, {"operands": ("w9", "#0x2a")}),
    ("signed_branch", 3, {"mnemonic": "b.ge"}),
    ("data_load_wrong_base", 6, {"operands": ("x8", "[x1, #208]")}),
    ("data_load_wrong_field", 6, {"operands": ("x8", "[x0, #216]")}),
    ("data_load_narrow", 6, {"operands": ("w8", "[x0, #208]")}),
    ("data_load_writeback", 6, {"operands": ("x8", "[x0, #208]!")}),
]:
    insns = list(slice_insns)
    insns[pos] = replace(insns[pos], **change)
    rejected(name, insns)
for spelling in ["b.cc", "b.lo"]:
    insns = list(slice_insns)
    insns[3] = replace(insns[3], mnemonic=spelling)
    insns[4] = replace(actual[0x8900], addr=0x88ec)
    assert recognize(insns, incoming) == (0x88e8, 42, False, 0x88ec, "ARM64_X8")
    checks["inverse_" + spelling] = True
# Boundary/carry behavior: original unsigned condition stays in the generated
# conjunction. A failed native guard must not become true through address wrap.
for length in [0, 1, 41, 42, 43, 65535, 2**32 - 1]:
    for nonlinear in {0, length // 2, length}:
        headlen = length - nonlinear
        for size in [1, 2, 41, 42, 43, 65535, 2**24 - 4096]:
            for start in [0, 0xffff800000001000, 2**64 - headlen - 1]:
                end = start + headlen
                assert end < 2**64
                scalar = headlen >= size
                pointer = ((start + size) % 2**64) <= end
                assert (scalar and pointer) == scalar
                assert ((not scalar) or not pointer) == (not scalar)
checks["scalar_and_pointer_boundaries_including_wrap"] = True

# These cases exercise the implicit writes as well as the explicit SP move
# that invalidated the original candidate. This mode never builds or loads B.
for name, op, operands in [
    ("context_postindex_load", "ldr", ("x8", "[x0]", "#8")),
    ("context_preindex_load", "ldr", ("x8", "[x0, #8]!")),
    ("context_pair_second_destination", "ldp", ("x8", "x0", "[sp]")),
    ("context_pair_first_destination", "ldp", ("x0", "x8", "[sp]")),
    ("context_alias_store", "str", ("w1", "[x8, #112]")),
    ("context_postindex_store", "str", ("w1", "[x0]", "#8")),
    ("stack_from_context_add", "add", ("sp", "x0", "#0")),
    ("stack_narrow_from_context", "sub", ("wsp", "w0", "#0x50")),
]:
    rejected(name, [gen.NativeInsn(0x88d8, op, operands, op + " " + ", ".join(operands)), *slice_insns])
insns = list(slice_insns)
insns[3] = replace(insns[3], mnemonic="b.hs")
assert recognize(insns, incoming) == expected
checks["carry_set_alias"] = True

for name, op, operands in [
    ("private_stack_preindex_push", "stp", ("x20", "x19", "[sp, #-16]!")),
    ("private_stack_postindex_load", "ldp", ("x20", "x19", "[sp]", "#16")),
]:
    prefix = gen.NativeInsn(0x88d8, op, operands, op + " " + ", ".join(operands))
    assert recognize([prefix, *slice_insns], incoming) == expected
    checks[name] = True

if sys.argv[1:] == ["--matcher-only"]:
    # Inspect existing ARM component-stage objects; the published root remains unchanged.
    root_native = ROOT / "vendor/build/native-bpf/arm64/stage/cilium"
    manifest = json.loads((root_native / "manifest.json").read_text())
    entries = sorted({(r["native_object"], r["symbol"]) for r in manifest["objects"] if "symbol" in r})
    corpus = []
    for objname, symbol in entries:
        native_input = root_native / objname
        text = subprocess.check_output(["aarch64-linux-gnu-objdump", "-dr", "--disassemble=" + symbol, str(native_input)], text=True)
        body = gen.parse_flat_instructions(text)
        targets = {gen.branch_target(i.operands[-1]) for i in body
                   if i.mnemonic in {"b", "bl", "cbz", "cbnz", "tbz", "tbnz"}
                   or i.mnemonic.startswith("b.")}
        targets |= {gen.branch_target(i.operands[1]) for i in body if i.mnemonic == "adr"}
        match = recognize(body, targets)
        corpus.append(dict(object=objname, symbol=symbol, input_sha256=hashlib.sha256(native_input.read_bytes()).hexdigest(),
                           instruction_count=len(body), matched=match))
    report = dict(at=datetime.now(timezone.utc).isoformat(), followed="resume18:32 packet/SP negative then20:17/20:32 keep094 ARM root ready",
                  generator_sha256=hashlib.sha256((ROOT / "kprog/arm64/micro-prog/generate_micro_sim_proofs.py").read_bytes()).hexdigest(),
                  test_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  manifest_sha256=hashlib.sha256((root_native / "manifest.json").read_bytes()).hexdigest(),
                  fixture=dict(path=str(fixture),sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),
                               disassembly_sha256=hashlib.sha256(disassembly.encode()).hexdigest()),
                  matcher_checks=checks, manifest_rows_without_explicit_symbol=[r for r in manifest["objects"] if "symbol" not in r],
                  review=dict(kernel_contract="vendor/linux-framework/include/linux/filter.h:897-903 data_end=data+skb_headlen; guarded size is unsigned len-data_len",
                              prefix_invariant="X0 is unchanged; SP starts private. Explicit SP writes must subtract an immediate from SP; legal A64 SP writeback addressing also adds only an immediate. No external store, call or alternate entry is admitted. Existing ABI stack layout and access handling remain unchanged.",
                              branch_semantics="The original NZCV test remains a conjunct. Only its successful immediately reached data load is fused; shared label retains the original load for other incoming edges. Packet range uses the same loaded pointer.",
                              scope="82 production lines implementing one ISA-wide guard pattern, no app/symbol selection or new product option. Historical diagnostic156766 accepted only the recorded B slice; no full request or ARM kernel acceptance inferred."),
                  corpus=corpus, matched_entries=sum(r["matched"] is not None for r in corpus),
                  scope="Offline ARM input admission and source review only. Standalone ELF functions, not the native-link request CFG; no B compilation/load, no guest, no x86 workload or execution. Published094 root unchanged; full B/Spark verdicts remain pending.")
    destination = ROOT / "kprog/results/arm64-offstack-20261130/entry-headlen-source-review.json"
    destination.write_text(json.dumps(report, indent=2) + "\n")
    (raw / "result.json").write_text(destination.read_text())
    print(json.dumps(dict(checks=len(checks), corpus_entries=len(corpus), matched=report["matched_entries"], generator=report["generator_sha256"])))
    sys.exit(0)
if sys.argv[1:]:
    raise SystemExit("usage: check_entry_skb_guard.py [--matcher-only]")

verifier_source = ROOT / "kprog/results/arm64-offstack-20261130/verify_generated_slice.cpp"
verifier = scratch / "verify-generated-slice"
verifier_build = ["g++", "-std=c++20", "-O2", "-I", str(ROOT / "kprog/libnativeloader/include"),
    "-I", str(ROOT / "vendor/libbpf/include/uapi"), "-I", str(ROOT / "vendor/libbpf/src"),
    str(verifier_source), str(ROOT / "runner/build-llvmbpf/native_loader/libnative_loader.a"),
    str(ROOT / "runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a"), "-lelf", "-lz", "-ldl", "-o", str(verifier)]
build = subprocess.run(verifier_build, capture_output=True, text=True)
(raw / "verifier-build.stderr").write_text(build.stderr)
build.check_returncode()
flags = ["-w", "-g", "-O2", "-mcpu=v4", "-target", "bpf", "-mllvm", "-bpf-stack-size=4096",
         "-D__TARGET_ARCH_arm64", "-I", ROOT / "vendor/libbpf/include/uapi", "-I", ROOT / "vendor/libbpf/src",
         "--sysroot=" + str(ROOT / ".cache/qemu-arm64-root"),
         "-I", ROOT / ".cache/qemu-arm64-root/usr/include/aarch64-linux-gnu"]
results = []
archive = raw / "entry-headlen-replay.tar.gz"
with tarfile.open(archive, "w:gz") as tar:
    for mode in ["legacy_scalar", "existing_guard_pointer_form"]:
        gen.entry_skb_headlen_branch = (lambda *args: None) if mode == "legacy_scalar" else recognize
        text = gen.render_program("recorded_headlen", "entry", OrderedDict(entry=slice_insns), "tc")
        text = text.replace('#include "../arm64_sim_local_bpf.h"', '#include ' + json.dumps(str(ROOT / "kprog/arm64/arm64_sim_local_bpf.h")))
        source.write_text(text)
        cmd = list(map(str, [ROOT / "kprog/stock-path/bin/clang", *flags, "-c", source, "-o", obj]))
        c = subprocess.run(cmd, capture_output=True, text=True)
        (raw / (mode + ".compile.stderr")).write_text(c.stderr)
        c.check_returncode()
        verified = subprocess.run([str(verifier), str(obj), str(native)], capture_output=True, text=True)
        (raw / (mode + ".verifier.log")).write_text(verified.stderr)
        results.append(dict(mode=mode, compile_command=cmd, compile_returncode=c.returncode,
            load_return=verified.returncode, verifier_stdout=verified.stdout,
            verifier_log=str(raw / (mode + ".verifier.log")),
            source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
            fd_closed_without_attach=True))
        for path, name in [(source, mode + "/trusted_arm64.bpf.c"), (obj, mode + "/trusted_arm64.bpf.o")]:
            tar.add(path, arcname=name)
    gen.entry_skb_headlen_branch = recognize
    for p in [Path(__file__), ROOT / "kprog/arm64/micro-prog/generate_micro_sim_proofs.py", raw / "native-arp.disassembly", verifier_source,
              *raw.glob("*.stderr"), *raw.glob("*.verifier.log")]:
        tar.add(p, arcname=str(p).lstrip("/"))
assert results[0]["load_return"] == 1, results
assert "packet" in (raw / "legacy_scalar.verifier.log").read_text(), "baseline did not reach packet refusal"
assert results[1]["load_return"] == 0, results
report = dict(recorded_at=datetime.now(timezone.utc).isoformat(), followed="todo 2026-11-28T15:52Z overridden by resume COORDINATOR2026-11-30T16:17Z",
    native_input=dict(path=str(native), sha256=hashlib.sha256(native.read_bytes()).hexdigest(), symbol="tail_handle_arp"),
    matcher_checks=checks, results=results, kernel=os.uname().release, verification_path="production internal::verify_generated_b", verifier_build_command=verifier_build,
    generator_sha256=hashlib.sha256((ROOT / "kprog/arm64/micro-prog/generate_micro_sim_proofs.py").read_bytes()).hexdigest(),
    scope="Recorded native headlen/packet-read diagnostic slice. Same production ARM header, B flags and common generator. Not full original source239/request or canonical Spark acceptance. Production loader creates and binds its ordinary unspecified-input map, relocates B, calls stock verifier and closes all descriptors without attach/execution. Original scalar branch and all emitted register/NZCV operations retained; only proven entry-SKB guard gains its equivalent pointer relation. Full39-program acceptance pending.",
    archive=dict(path=str(archive), bytes=archive.stat().st_size, sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))
(raw / "result.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
