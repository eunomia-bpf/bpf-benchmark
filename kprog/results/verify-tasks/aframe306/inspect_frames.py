"""Read retained ELF frame accesses and their BTF source locations."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        btf = elf.get_section_by_name(".BTF").data()
        _, _, _, header, _, _, string_offset, string_size = struct.unpack_from(
            "<HBBIIIII", btf
        )
        strings = btf[header + string_offset:header + string_offset + string_size]

        def string(offset):
            return strings[offset:strings.index(b"\0", offset)].decode()

        ext = elf.get_section_by_name(".BTF.ext").data()
        _, _, _, ext_header, _, _, line_offset, line_size = struct.unpack_from(
            "<HBBIIIII", ext
        )
        position = ext_header + line_offset
        end = position + line_size
        record_size, = struct.unpack_from("<I", ext, position)
        position += 4
        lines = {}
        while position < end:
            section_name, count = struct.unpack_from("<II", ext, position)
            position += 8
            records = []
            for _ in range(count):
                offset, filename, source, location = struct.unpack_from(
                    "<IIII", ext, position
                )
                records.append(dict(
                    instruction=offset // 8, file=string(filename),
                    source=string(source), line=location >> 10,
                    column=location & 1023,
                ))
                position += record_size
            lines[string(section_name)] = records

        results = []
        for section in elf.iter_sections():
            if not section["sh_flags"] & 4:
                continue
            code = section.data()
            accesses = []
            for offset in range(0, len(code), 8):
                opcode, registers, displacement, _ = struct.unpack_from(
                    "<BBhi", code, offset
                )
                kind = opcode & 7
                base = registers >> 4 if kind == 1 else registers & 15
                if kind in (1, 2, 3) and opcode & 0xe0 == 0x60 and base == 10:
                    accesses.append(dict(instruction=offset // 8,
                                         offset=displacement,
                                         opcode=hex(opcode)))
            beyond = [item for item in accesses if item["offset"] < -512]
            first = dict(beyond[0]) if beyond else None
            if first:
                previous = [line for line in lines.get(section.name, [])
                            if line["instruction"] <= first["instruction"]]
                first["line_info"] = previous[-1] if previous else None
            results.append(dict(
                section=section.name, instructions=len(code) // 8,
                minimum_stack_offset=min((a["offset"] for a in accesses), default=0),
                frame_accesses_beyond_512=len(beyond),
                first_frame_access_beyond_512=first,
            ))
    return dict(object=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                sections=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("object", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = inspect(args.object)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    for section in result["sections"]:
        first = section["first_frame_access_beyond_512"]
        print(section["section"], "minimum", section["minimum_stack_offset"],
              "first beyond 512", None if not first else first["instruction"])
