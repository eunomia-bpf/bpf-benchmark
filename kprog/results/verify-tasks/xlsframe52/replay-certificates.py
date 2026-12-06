"""Replay constant certificates and correlated SSA predicates independently.

The correlated rule uses only equal-width pointer casts, phi selections, and
identical SSA values. It does not trust the search solver's printed expressions.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


def correlated(core, edges, definitions, components):
    incoming = {}
    for parent, block in edges:
        if block in incoming and incoming[block] != parent:
            raise ValueError("conflicting incoming edges")
        incoming[block] = parent
    used = set()
    visited = set()

    def alias(value, width, active=frozenset()):
        if value == "null":
            return ("constant", width, 0)
        if re.fullmatch(r"-?\d+", value):
            return ("constant", width, int(value) % (1 << width))
        if value not in definitions:
            return ("external", width, value)
        if value in active:
            raise ValueError("recurrent alias")
        visited.add(value)
        row = definitions[value]
        block = row["block"]
        # A static SSA binding can be used as a shared value here only when its
        # defining block cannot execute again on a path containing the core.
        cid = components["component"]["null" if block is None else str(block)]
        if components["sizes"][cid] != 1 or str(block) in components.get("self_loops", []):
            raise ValueError("recurrent defining block")
        operation = row["operation"].split(", !")[0]
        match = re.fullmatch(r"phi (i\d+|ptr) (.*)", operation)
        if match:
            source_width = 64 if match[1] == "ptr" else int(match[1][1:])
            if source_width != width:
                raise ValueError("phi width mismatch")
            parent = incoming[block]
            arms = {int(p): x for x, p in re.findall(r"\[ (.*?), %(\d+) \]", match[2])}
            used.add((parent, block))
            return alias(arms[parent], width, active | {value})
        match = re.fullmatch(r"(ptrtoint|inttoptr) (i\d+|ptr) (.+) to (i\d+|ptr)", operation)
        if match:
            sw = 64 if match[2] == "ptr" else int(match[2][1:])
            tw = 64 if match[4] == "ptr" else int(match[4][1:])
            if sw == tw == width:
                return alias(match[3], width, active | {value})
        return ("ssa", width, value)

    required = {}
    contradiction = None
    for branch in core:
        operation = definitions[branch["value"]]["operation"].split(", !")[0]
        match = re.fullmatch(r"icmp (eq|ne) (i\d+|ptr) ([^,]+), (.+)", operation)
        if not match:
            raise ValueError("unsupported correlated predicate")
        width = 64 if match[2] == "ptr" else int(match[2][1:])
        atom = tuple(sorted((alias(match[3], width), alias(match[4], width))))
        truth = bool(branch["truth"]) != (match[1] == "ne")
        used.add((branch["block"], branch["target"]))
        if atom in required and required[atom] != truth:
            contradiction = atom
        required[atom] = truth
    if contradiction is None:
        raise ValueError("no opposite correlated predicates")
    if not used <= set(map(tuple, edges)):
        raise ValueError("missing alias dependency")
    return dict(rule="opposite SSA predicates", atom=contradiction,
                definitions=sorted(visited), edges=edges)


def main():
    parser = argparse.ArgumentParser()
    for name in ["source", "components", "known-checker", "output"]:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--evidence", type=Path, nargs="+", required=True)
    args = parser.parse_args()
    source = json.loads(args.source.read_text())
    components = json.loads(args.components.read_text())
    source_hash = hashlib.sha256(args.source.read_bytes()).hexdigest()
    if components["source_sha256"] != source_hash:
        raise ValueError("CFG components belong to another source")
    components["self_loops"] = {block for block, lines in source["blocks"].items()
                               if any(re.search(r"label %" + block + r"\b", line) for line in lines)}
    seen = set()
    single = []
    multiple = []
    for path in args.evidence:
        for row in json.loads(path.read_text())["candidates"]:
            for record in row["iterations"]:
                constraint = record.get("constraints", {})
                if constraint.get("status") != "unsat":
                    continue
                edges = constraint["excluded_edge_conjunction"]
                key = json.dumps(edges)
                if key in seen:
                    continue
                seen.add(key)
                for parent, target in edges:
                    block = source["blocks"]["null" if parent is None else str(parent)]
                    assert any(re.search(r"label %" + str(target) + r"\b", line) for line in block)
                for core in constraint["core"]:
                    lines = source["blocks"][str(core["block"])]
                    branches = [re.fullmatch(r"br i1 ([^,]+), label %(\d+), label %(\d+)", line.split(", !")[0]) for line in lines]
                    branch = next(value for value in branches if value)
                    assert core["value"] == branch[1]
                    assert core["target"] == int(branch[2] if core["truth"] else branch[3])
                    assert (core["block"], core["target"]) in map(tuple, edges)
                if len(constraint["core"]) == 1:
                    single.append(record)
                else:
                    multiple.append(correlated(constraint["core"], edges, source["defs"], components))
    filtered = args.output.with_suffix(".single-input.json")
    filtered.write_text(json.dumps(dict(candidates=[dict(iterations=single)])))
    single_output = args.output.with_suffix(".single-checks.json")
    subprocess.run([sys.executable, str(args.known_checker), "--source", str(args.source),
                    "--evidence", str(filtered), "--output", str(single_output)], check=True,
                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
    checks = json.loads(single_output.read_text())
    for certificate in checks["certificates"]:
        for value in certificate["definitions"]:
            block = str(source["defs"][value]["block"])
            if components["sizes"][components["component"][block]] != 1 or block in components["self_loops"]:
                raise ValueError("recurrent constant-certificate binding")
    result = dict(source_sha256=source_hash,
                  evidence_sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in args.evidence},
                  unique=len(seen), constant_checked=checks["checked"], correlated_checked=len(multiple),
                  open=0, correlated=multiple)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key.endswith("checked") or key in ["unique", "open"]}))


if __name__ == "__main__":
    main()
