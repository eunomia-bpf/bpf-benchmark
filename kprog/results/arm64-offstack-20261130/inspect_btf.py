"""Inspect the actual canonical ARM Image BTF without booting or rebuilding."""
import hashlib
import json
from pathlib import Path
import re
import struct
from elftools.elf.elffile import ELFFile

BASE = Path('/workspaces/.agent-state/kprog-ck/build-arm64')
with (BASE/'vmlinux').open('rb') as source:
    elf = ELFFile(source)
    btf = elf.get_section_by_name('.BTF').data()
    symbols = elf.get_section_by_name('.symtab')
    address = lambda name: symbols.get_symbol_by_name(name)[0]['st_value']
    image_offset = address('__start_BTF') - address('_text')
image = (BASE/'arch/arm64/boot/Image').read_bytes()
embedded = image[image_offset:image_offset+len(btf)]
assert embedded == btf, 'Image BTF differs from canonical vmlinux'
magic, version, flags, header, type_offset, type_bytes, string_offset, string_bytes = struct.unpack_from('<HBBIIIII', btf)
assert (magic, version, flags) == (0xeb9f, 1, 0)
strings = btf[header+string_offset:header+string_offset+string_bytes]
position, end = header+type_offset, header+type_offset+type_bytes
types, functions, invalid = 0, 0, []
# BTF UAPI kind payload sizes. Only aggregate/prototype kinds repeat by vlen.
sizes = {1:4, 2:0, 3:12, 4:12, 5:12, 6:8, 7:0, 8:0, 9:0,
         10:0, 11:0, 12:0, 13:8, 14:4, 15:12, 16:0, 17:4, 18:0, 19:12}
while position < end:
    name, info, size = struct.unpack_from('<III', btf, position)
    kind, count = info >> 24 & 31, info & 65535
    types += 1
    if kind == 12:
        functions += 1
        text = strings[name:strings.index(b'\0', name)]
        if len(text) > 512 or not re.fullmatch(rb'[A-Za-z_][A-Za-z_0-9]*', text):
            invalid.append(dict(type_id=types, name=text.decode(errors='replace')))
    position += 12 + sizes[kind] * (count if kind in (4,5,6,13,15,19) else 1)
assert position == end
print(json.dumps(dict(
    image=str(BASE/'arch/arm64/boot/Image'), image_bytes=len(image),
    image_sha256=hashlib.sha256(image).hexdigest(),
    embedded_btf_equals_vmlinux=True, btf_bytes=len(btf), image_btf_offset=image_offset,
    btf_sha256=hashlib.sha256(btf).hexdigest(), types=types, functions=functions,
    invalid_function_names=invalid, reported_spark_type_id=126272,
    reported_spark_type_exists=126272 <= types,
    compiler=(BASE/'include/generated/compile.h').read_text(),
    kernel_version=(BASE/'include/generated/utsversion.h').read_text(),
    config_toolchain=[line for line in (BASE/'.config').read_text().splitlines()
                      if line.startswith(('CONFIG_CC_VERSION_TEXT=', 'CONFIG_PAHOLE_VERSION=', 'CONFIG_DEBUG_INFO_DWARF'))],
    scope='Offline identity/name inspection only; no boot or verifier acceptance claimed.'
), indent=2))
assert not invalid, 'Canonical BTF has invalid FUNC identifiers'
