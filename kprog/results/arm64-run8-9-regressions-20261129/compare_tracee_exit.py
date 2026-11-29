"""Read the Tracee exit body's direct symbol-call closure in retained ARM P."""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import json
import os
import subprocess
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "tracee-exit-code"
spec = importlib.util.spec_from_file_location("tracee_object_reader", HERE / "compare_tracee_objects.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def direct_closure(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        functions = {s.name: s for s in symbols.iter_symbols()
                     if s["st_info"]["type"] == "STT_FUNC"
                     and isinstance(s["st_shndx"], int) and s["st_size"]}
        todo, seen, edges = ["trace_sys_exit"], set(), []
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            function = functions[name]
            seen.add(name)
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] != function["st_shndx"]:
                    continue
                for relocation in section.iter_relocations():
                    offset = relocation["r_offset"] - function["st_value"]
                    if not 0 <= offset < function["st_size"] or relocation["r_info_type"] not in (282, 283):
                        continue
                    target = symbols.get_symbol(relocation["r_info_sym"])
                    if target["st_info"]["type"] == "STT_SECTION":
                        resolved = [n for n, s in functions.items()
                                    if s["st_shndx"] == target["st_shndx"]
                                    and s["st_value"] == target["st_value"] + relocation["r_addend"]]
                        if not resolved:
                            raise RuntimeError((path, name, offset, "unresolved section branch"))
                    else:
                        resolved = [target.name] if target.name in functions else []
                    edges.append(dict(caller=name, offset=offset, target=target.name,
                                      type=relocation["r_info_type"], defined_targets=resolved))
                    todo.extend(resolved)
        return sorted(seen), edges


def main():
    os.sched_setaffinity(0, {16, 18})
    OUT.mkdir(exist_ok=False)
    reader.OUT = OUT
    suffix = "artifacts/user/native-bpf/arm64/tracee/tracee.native.o"
    paths = dict(run9=Path("/workspaces/kprog-raw/arm64-spark-objects-20261129/root.run9-20261129") / suffix,
                 run10_current_P=ROOT / ".cache/qemu-arm64-root" / suffix)
    records, sections, bytes_by_label = {}, {}, {}
    for label, path in paths.items():
        names, edges = direct_closure(path)
        reader.SYMBOLS = tuple(names)
        records[label], sections[label] = reader.read_object(path, label)
        records[label]["direct_call_edges"] = edges
        bytes_by_label[label] = path.read_bytes()
        records[label]["sha256"] = hashlib.sha256(bytes_by_label[label]).hexdigest()
    a, b = (records[label]["entries"] for label in paths)
    comparison = dict(
        whole_object_equal=bytes_by_label["run9"] == bytes_by_label["run10_current_P"],
        sections_equal={name: sections["run9"][name] == data
                        for name, data in sections["run10_current_P"].items()},
        functions={name: dict(present=[name in a, name in b],
                             text_equal=a[name]["text_hex"] == b[name]["text_hex"] if name in a and name in b else None,
                             relocations_equal=a[name]["relocations"] == b[name]["relocations"] if name in a and name in b else None)
                   for name in sorted(a.keys() | b.keys())},
    )
    result = dict(
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        objects=records, comparison=comparison,
        scope=("Static P instructions, relocation targets and embedded IR. Current P was retained "
               "across the f432-to-83f8 common-products refresh. This is not captured hardware "
               "installed code. The direct-relocation closure excludes runtime program-array "
               "tail targets and indirect calls. Load-time bindings, map state and path frequency "
               "remain separate; no build, guest, image or benchmark change."),
    )
    (OUT / "review.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(comparison, indent=2))


if __name__ == "__main__":
    main()
