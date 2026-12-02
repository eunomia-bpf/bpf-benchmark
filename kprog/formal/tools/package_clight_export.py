"""Package complete Clight declarations and verify byte-exact reconstruction."""
from pathlib import Path
import hashlib
import json
import re
import sys

source, target, receipt = map(Path, sys.argv[1:])
raw = source.read_bytes()
text = raw.decode()
namespace = re.search(r"^namespace (\w+)$", text, re.M)[1]
first = re.search(r"^(?:@\[[^\n]+\] )?def ", text, re.M).start()
suffix = re.search(r"end " + namespace + r"\n+\Z", text)[0]
prefix, body = text[:first], text[first:-len(suffix)]
starts = [m.start() for m in re.finditer(r"^(?:@\[[^\n]+\] )?def ", body, re.M)]
assert starts and starts[0] == 0
groups, current = [], ""
for a, b in zip(starts, starts[1:] + [len(body)]):
    declaration = body[a:b]
    if current and len((current + declaration).encode()) > 750000:
        groups.append(current)
        current = ""
    current += declaration
if current:
    groups.append(current)
directory = target.with_name(target.stem + "Parts")
directory.mkdir(exist_ok=True)
module = "KProgFormal.Clight." + directory.name + "."
records, reconstructed = [], prefix
for index, group in enumerate(groups):
    name = "Part" + str(index).zfill(3)
    path = directory / (name + ".lean")
    header = prefix if index == 0 else (
        "import " + module + "Part" + str(index - 1).zfill(3)
        + "\nopen CC\n\nnamespace " + namespace + "\n\n")
    logical = re.sub(r"(?m)^(@\[noinline\] )?def ",
                     lambda m: (m[1] or "") + "noncomputable def ", group)
    path.write_text(header + logical + suffix)
    actual = path.read_text()
    payload = actual[len(header):-len(suffix)]
    restored = re.sub(r"(?m)^(@\[noinline\] )?noncomputable def ",
                      lambda m: (m[1] or "") + "def ", payload)
    assert restored == group
    reconstructed += restored
    records.append({"module": module + name, "body_bytes": len(logical.encode()),
                    "sha256": hashlib.sha256(actual.encode()).hexdigest()})
reconstructed += suffix
assert reconstructed.encode() == raw
active = {"Part" + str(i).zfill(3) + ".lean" for i in range(len(groups))}
for obsolete in directory.glob("Part[0-9][0-9][0-9].lean"):
    if obsolete.name not in active:
        print("removed obsolete generated part", obsolete)
        obsolete.unlink()
target.write_text("import " + module + "Part" + str(len(groups) - 1).zfill(3) + "\n")
receipt.parent.mkdir(parents=True, exist_ok=True)
receipt.write_text(json.dumps({
    "original_export_sha256": hashlib.sha256(raw).hexdigest(),
    "original_export_bytes": len(raw),
    "declarations": len(starts), "parts": records,
    "reconstruction_byteequal": True,
    "scope": "All original declarations in order; only imports, namespaces and noncomputable modifiers are added."
}, indent=2) + "\n")
print(target.stem, len(groups), "parts; byte-exact reconstruction")
