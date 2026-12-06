"""Check decoded budget selection over all unsigned order partitions.

This is an offline source proof. It emits no bytecode and changes no lowering.
The selection blocks contain only copies, unsigned comparisons, zero tests,
and branches. Their behavior therefore depends only on the total preorder of
0, declared length L, remaining budget B, and the literal bound 4094.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path


REGIONS = [
    dict(entry=0x2271, end=0x22BA, length="r14", debit="QWORD PTR [rsp]",
         add=0x4284, compare=0x4287, zero=0x428D, subtract=0x4293,
         branch=0x4298, exhausted=0x429A, clear=0x429F, store=0x42A1,
         continuation=0x42A6, debit_load=0x428F),
    dict(entry=0x431D, end=0x4379, length="QWORD PTR [rsp+0x20]",
         debit="QWORD PTR [rsp]", add=0x446F, compare=0x4474,
         zero=0x447A, subtract=0x4480, branch=0x4485, exhausted=0x4487,
         clear=0x448C, store=0x448E, continuation=0x4493, debit_load=0x447C),
    dict(entry=0x4508, end=0x455A, length="QWORD PTR [rsp]", debit="rbp",
         add=0x4644, compare=0x4648, zero=0x464E, subtract=0x4650,
         branch=0x4655, exhausted=0x4657, clear=0x465C, store=0x465E,
         continuation=0x4663),
    dict(entry=0x46CF, end=0x4725, length="QWORD PTR [rsp+0x20]", debit="rbp",
         add=0x47D5, compare=0x47DA, zero=0x47E0, subtract=0x47E2,
         branch=0x47E7, exhausted=0x47E9, clear=0x47EE, store=0x47F0,
         continuation=0x47F5),
]
BUDGET = "QWORD PTR [rsp+0x28]"


def partitions():
    # Surjective ranks enumerate every weak ordering; 0 is minimal and K > 0.
    for l, b, k in itertools.product(range(4), repeat=3):
        ranks = {"0": 0, "L": l, "B": b, "K": k}
        used = set(ranks.values())
        if k and used == set(range(max(used) + 1)):
            yield ranks


def selection(by, region, ranks):
    values = {region["length"]: "L", BUDGET: "B"}
    if region["entry"] == 0x2271:
        values["r14"] = "L"
    pc, comparison, path = region["entry"], None, []

    def read(operand):
        if operand == "0x0":
            return "0"
        if operand == "0xffe":
            return "K"
        if operand.startswith("0x"):
            return operand
        return values[operand]

    while pc not in (region["end"], 0x6A9):
        assert len(path) < 32, (hex(pc), path)
        path.append(hex(pc))
        i = by[pc]
        op, a = i["op"], i["args"]
        nextpc = int(i["end"], 16)
        if op == "mov":
            values[a[0]] = read(a[1])
        elif op == "cmp":
            comparison = ranks[read(a[0])] - ranks[read(a[1])]
        elif op == "test":
            assert a[0] == a[1]
            comparison = ranks[read(a[0])]
        elif op.startswith("j"):
            taken = (True if op == "jmp" else
                     {"jb": comparison < 0, "ja": comparison > 0,
                      "jne": comparison != 0, "je": comparison == 0}[op])
            if taken:
                nextpc = int(a[0].split()[0], 16)
        else:
            raise AssertionError((hex(pc), op))
        pc = nextpc
    return pc, values, path


def check_region(by, region):
    accepted = declined = sentinel = nonzero = 0
    paths = set()
    for ranks in partitions():
        pc, values, path = selection(by, region, ranks)
        desired_rank = ranks["L"] if ranks["B"] == 0 else min(ranks["L"], ranks["B"])
        expected_accept = desired_rank <= ranks["K"]
        assert (pc == region["end"]) == expected_accept, (region, ranks, path)
        if not expected_accept:
            declined += 1
            continue
        accepted += 1
        length, debit = values[region["length"]], values[region["debit"]]
        assert ranks[length] == desired_rank, (region, ranks, values)
        paths.add(tuple(path))
        if ranks["B"]:
            nonzero += 1
            assert ranks[debit] == ranks[length], (region, ranks, values)
        else:
            sentinel += 1
        assert ranks[values[BUDGET]] == ranks["B"]

    def expect(pc, op, args):
        assert by[pc]["op"] == op and by[pc]["args"] == args, hex(pc)

    expect(region["add"], "add", ["r13", region["length"]])
    expect(region["compare"], "cmp", [BUDGET, "0x0"])
    assert int(by[region["add"]]["end"], 16) == region["compare"]
    assert int(by[region["compare"]]["end"], 16) == region["zero"]
    expect(region["zero"], "je", by[region["zero"]]["args"])
    assert int(by[region["zero"]]["args"][0].split()[0], 16) == region["clear"]
    debit = region["debit"]
    if "debit_load" in region:
        expect(region["debit_load"], "mov", ["rax", debit])
        assert int(by[region["zero"]]["end"], 16) == region["debit_load"]
        assert int(by[region["debit_load"]]["end"], 16) == region["subtract"]
        debit = "rax"
    else:
        assert int(by[region["zero"]]["end"], 16) == region["subtract"]
    expect(region["subtract"], "sub", [BUDGET, debit])
    assert int(by[region["subtract"]]["end"], 16) == region["branch"]
    expect(region["branch"], "jne", by[region["branch"]]["args"])
    assert int(by[region["branch"]]["args"][0].split()[0], 16) == region["continuation"]
    assert int(by[region["branch"]]["end"], 16) == region["exhausted"]
    expect(region["exhausted"], "jmp", by[region["exhausted"]]["args"])
    assert int(by[region["exhausted"]]["args"][0].split()[0], 16) == 0x62C
    expect(region["clear"], "xor", ["eax", "eax"])
    assert int(by[region["clear"]]["end"], 16) == region["store"]
    expect(region["store"], "mov", [BUDGET, "rax"])
    assert int(by[region["store"]]["end"], 16) == region["continuation"]
    return dict(entry=hex(region["entry"]), selection_end=hex(region["end"]),
                partitions=accepted + declined, accepted=accepted,
                native_declines=declined, nonzero=nonzero, sentinel=sentinel,
                paths=len(paths), length_operand=region["length"],
                debit_operand=region["debit"], add=hex(region["add"]),
                subtract=hex(region["subtract"]),
                scope="Selection and update blocks; intervening preservation remains a separate premise.")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("native_json", type=Path)
    p.add_argument("native_object", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rows = json.loads(args.native_json.read_text())
    by = {int(r["P"], 16): r for r in rows}
    digest = hashlib.sha256(args.native_object.read_bytes()).hexdigest()
    assert digest == "f820943c422950b02d1c888414f01f26209345d05297a52e60316965dde15fd1"
    reports = [check_region(by, r) for r in REGIONS]
    mutations = []
    for pc, args2 in [(0x2282, ["QWORD PTR [rsp]", "r14"]),
                      (0x4360, ["QWORD PTR [rsp+0x20]", BUDGET]),
                      (0x4650, [BUDGET, "r13"]),
                      (0x47E0, ["47e2 <generic_retkprobe_event+0x47e2>"])]:
        original = by[pc]
        by[pc] = dict(original, args=args2)
        try:
            [check_region(by, r) for r in REGIONS]
        except AssertionError:
            mutations.append(hex(pc))
        else:
            raise AssertionError("mutation not detected: " + hex(pc))
        finally:
            by[pc] = original
    output = dict(native_sha256=digest,
                  decoded_rows_sha256=hashlib.sha256(args.native_json.read_bytes()).hexdigest(),
                  regions=reports, mutations_detected=mutations,
                  theorem="For nonzero budget, the selection block's ADD length equals its SUB debit; zero budget skips SUB. Selected length is at most 4094 on each admitted path.",
                  premises=["Decoded rows correspond to the identified native object.",
                            "Selected operands and budget survive the intervening copy region.",
                            "A reconstruction separately retains its origin values and sentinel progress."],
                  production_transformation=False)
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print("regions", len(reports), "unsigned order partitions", sum(r["partitions"] for r in reports),
          "mutations detected", len(mutations))


if __name__ == "__main__":
    main()
