#!/usr/bin/env python3
"""Lab 02 verdict: five cells, five rules, and whether you fixed them.

A cell counts as fixed when it is clean under BOTH rule sets and netgen still
recognises it as the inverter it started as. Deleting the offending shape
usually satisfies the first and fails the second, which is the point.
"""
from __future__ import annotations

import pathlib
import re
import sys

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"
CELLS = ["drc_01", "drc_02", "drc_03", "drc_04", "drc_05"]

# What each cell looks like before you touch it.
AS_SHIPPED = {
    "drc_01": (3, 3, "N-well overlap of P-Diffusion < 0.18um (diff/tap.8)"),
    "drc_02": (2, 2, "Local interconnect overlap of poly contact < 0.08um in one direction (li.5)"),
    "drc_03": (14, 14, "poly overlap of poly contact < 0.05um (licon.8)"),
    "drc_04": (2, 2, "Local interconnect spacing < 0.17um (li.3)"),
    "drc_05": (0, 1, "All nwells must contain metal-connected N+ taps (nwell.4)"),
}


def read_report():
    path = RESULTS / "report.txt"
    if not path.exists():
        sys.exit("results/report.txt is missing - Magic did not finish. Read results/magic.log")
    fast, full, why = {}, {}, {c: [] for c in CELLS}
    for line in path.read_text().splitlines():
        parts = line.split(" ", 2)
        if len(parts) < 3:
            continue
        cell, kind, rest = parts
        if kind == "FAST":
            fast[cell] = int(rest)
        elif kind == "FULL":
            full[cell] = int(rest)
        elif kind == "WHY" and rest not in why[cell]:
            why[cell].append(rest)
    return fast, full, why


def property_errors(text: str) -> list[str]:
    """netgen's property errors, one line per device parameter: a transistor wired
    as in the schematic, with another W or L. netgen still ends with "Circuits
    match uniquely." for these, then says "Property errors were found." (for a
    cell inside the block, it lists the cell under "The following cells had
    property errors:" instead), so a match alone is not a pass."""
    found, cell, device = [], "", ""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("Subcircuit summary:") and i + 1 < len(lines):
            m = re.match(r"Circuit 1:\s*(\S+)", lines[i + 1])
            cell = m.group(1) if m else ""
        m = re.match(r"(\S+?):(\S+) vs\. \S+?:(\S+):$", line)
        if m:
            kind = next((k for k in ("nfet", "pfet") if k in m.group(1)), m.group(1))
            # A device in a subcell the cell places reads "n0/sky130_fd_pr__nfet_01v8:0": keep "n0".
            name, ref = (n.split("/")[0] if "/" in n else "X" + n for n in m.group(2, 3))
            device = (f"{kind} {name} in {cell}", ref)
            continue
        m = re.match(r"\s+(\w+) circuit1:\s*(\S+)\s+circuit2:\s*(\S+)", line)
        if m and device:
            name, unit = {"w": ("W", " um"), "l": ("L", " um")}.get(m.group(1).lower(), (m.group(1), ""))
            found.append(f"{device[0]}: {name} = {m.group(2)}{unit}, and {m.group(3)}{unit} "
                         f"in the schematic ({device[1]})")
    if not found and re.search(r"Property errors were found|with property errors|cells had property errors", text):
        found.append("netgen found property errors. Read the lines after \"with property errors\" in the report.")
    return found


def lvs(cell: str) -> str:
    path = RESULTS / f"{cell}.lvs.report"
    if not path.exists():
        return "no report"
    text = path.read_text()
    if "Circuits match uniquely" in text:
        return "wrong W or L" if property_errors(text) else "match"
    match = re.search(r"Final result:\s*(.+)", text)
    return (match.group(1).strip().rstrip(".") if match else "unknown")


def main() -> int:
    fast, full, why = read_report()
    print()
    print("  FIVE CELLS, FIVE MISTAKES")
    print()
    print(f"  {'cell':<9}{'DRC default':>12}{'DRC full':>10}   {'LVS':<24}")
    print(f"  {'-'*9}{'-'*12}{'-'*10}   {'-'*24}")
    fixed = []
    for c in CELLS:
        v = lvs(c)
        done = fast.get(c, 1) == 0 and full.get(c, 1) == 0 and v == "match"
        fixed.append(done)
        mark = "ok " if done else "   "
        print(f"  {mark}{c:<6}{fast.get(c, '?'):>12}{full.get(c, '?'):>10}   {v:<24}")
    print()

    for c in CELLS:
        if why[c]:
            print(f"  {c} still breaks:")
            for w in why[c]:
                print(f"      {w}")
    if any(why.values()):
        print()

    # Per cell, not across all of them: a student who erases drc_04's pad has to
    # be told about drc_04 even though drc_05 is still broken in a different way.
    # Guarding this with all() meant the message only ever appeared once every
    # other cell was already finished - i.e. never, when the experiment is run.
    resized = [c for c in CELLS if lvs(c) == "wrong W or L"
               and fast.get(c, 1) == 0 and full.get(c, 1) == 0]
    for c in resized:
        print(f"  Note: {c} is clean and still an inverter, and netgen finds a transistor")
        print("  whose size is not the schematic's:")
        for p in property_errors((RESULTS / f"{c}.lvs.report").read_text()):
            print(f"      {p}")
        print("  W is the height of the diffusion under the gate, and L is the width of")
        print("  the poly where it crosses the diffusion. Put them back, and fix the")
        print("  rule by moving or resizing another shape.")
        print()
    broke_circuit = [c for c in CELLS if lvs(c) not in ("match", "wrong W or L")
                     and fast.get(c, 1) == 0 and full.get(c, 1) == 0]
    if broke_circuit:
        print("  Note: " + ", ".join(broke_circuit) + " is clean and no longer an inverter.")
        print("  Erasing the shape that broke the rule is not a fix. Move it, resize it,")
        print("  or add the thing it needed - the circuit has to survive.")
        print()

    if all(fixed):
        print("PASS  All five are clean under both rule sets and all five are still the")
        print("      inverter you started with. You have now read five real SKY130 rule")
        print("      names and know what each one is protecting.")
        print()
        print("      The one worth remembering is drc_05. It was clean under the default")
        print("      rule set from the very first run, and wrong the whole time.")
        return 0

    todo = [c for c, ok in zip(CELLS, fixed) if not ok]
    print(f"FAIL  Still to fix: {', '.join(todo)}")
    print()
    print(f"      Open a cell in Magic (`cd mag; magic -d X11 {todo[0]} &`), run")
    print("      Drc > DRC update, and read the rule with Drc > DRC report or")
    print("      Options > DRC Manager. If the DRC button shows no count, choose")
    print("      Drc > DRC Complete and run Drc > DRC update again.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
