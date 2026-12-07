#!/usr/bin/env python3
"""Give the saved-stack POP assignment its standard-C statement form.

The production macro uses a GNU statement expression with two local labels.
Clight accepts the same body as a statement, assigning its final value to the
original destination. Keep the fallback read inside that body: evaluating it
as a function argument would also read bytes on the saved-value path.
"""

import pathlib
import re
import sys


POP_ASSIGNMENT = re.compile(
    r"(?P<destination>__x86_pp_saved)\s*=\s*\(\{\s*"
    r"__label__\s+__x86_sv_pop_raw\s*,\s*__x86_sv_pop_done\s*;"
    r"(?P<body>.*?)\b__x86_sv_result\s*;\s*\}\)",
    re.DOTALL,
)


def normalize(source: str) -> str:
    serial = 0

    def statement(match: re.Match[str]) -> str:
        nonlocal serial
        serial += 1
        body = re.sub(
            r"\b__x86_sv_pop_(raw|done)\b",
            lambda label: f"__kprog_clight_pop_{serial}_{label.group(1)}",
            match["body"],
        )
        return f"do {{{body}{match['destination']}=__x86_sv_result; }} while (0)"

    return POP_ASSIGNMENT.sub(statement, source)


if __name__ == "__main__":
    path = pathlib.Path(sys.argv[1])
    source = path.read_text()
    result = normalize(source)
    if result != source:
        path.write_text(result)
