#!/usr/bin/env python3
"""Generate a unified cross-family cognate table (`cognates.md`) from part-*/vocab.md."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from audit import PARTS, parse_vocab
from sca import ROOT


def _extract_gloss(definition: str) -> str:
    """Shorten a dictionary definition line for compact cognate table display."""
    s = definition.strip()
    s = re.sub(r"\\(\[|\]|-)", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"^(noun|verb|modifier|interjection|particle|pronoun)(\s*\[\d+\])?\.\s*", "", s)
    s = re.sub(r"\blife\.\w+\s+", "", s)
    s = s.replace("|", "/")
    if len(s) > 48:
        s = s[:45].rstrip(" ,;") + "…"
    return s or "—"


def build_cognates_md(root: Path = ROOT) -> str:
    vocabs = {p: parse_vocab(root / p / "vocab.md") for p in PARTS}

    # Index Part 3d (2a+2c) and Part 3f (2a+2b) entries back to their parents
    p3d_by_2a: dict[str, list[str]] = {}
    p3d_by_2c: dict[str, list[str]] = {}
    for hw3d, ent3d in vocabs["part-3d"].items():
        if not ent3d.from_3d:
            continue
        for m in re.finditer(r"2a\s+\*([^*]+)\*", ent3d.from_3d):
            p3d_by_2a.setdefault(m.group(1), []).append(hw3d)
        for m in re.finditer(r"2c\s+\*([^*]+)\*", ent3d.from_3d):
            p3d_by_2c.setdefault(m.group(1), []).append(hw3d)
        for m in re.finditer(r"2a/2c\s+\*([^*]+)\*", ent3d.from_3d):
            p3d_by_2a.setdefault(m.group(1), []).append(hw3d)
            p3d_by_2c.setdefault(m.group(1), []).append(hw3d)

    p3f_by_2a: dict[str, list[str]] = {}
    p3f_by_2b: dict[str, list[str]] = {}
    for hw3f, ent3f in vocabs["part-3f"].items():
        if not ent3f.from_3d:
            continue
        for m in re.finditer(r"2a\s+\*([^*]+)\*", ent3f.from_3d):
            p3f_by_2a.setdefault(m.group(1), []).append(hw3f)
        for m in re.finditer(r"2b\s+\*([^*]+)\*", ent3f.from_3d):
            p3f_by_2b.setdefault(m.group(1), []).append(hw3f)
        for m in re.finditer(r"2a/2b\s+\*([^*]+)\*", ent3f.from_3d):
            p3f_by_2a.setdefault(m.group(1), []).append(hw3f)
            p3f_by_2b.setdefault(m.group(1), []).append(hw3f)

    p4e_by_3d: dict[str, list[str]] = {}
    p4e_by_3f: dict[str, list[str]] = {}
    for hw4e, ent4e in vocabs["part-4e"].items():
        if not ent4e.from_3d:
            continue
        for m in re.finditer(r"3d\s+\*([^*]+)\*", ent4e.from_3d):
            p4e_by_3d.setdefault(m.group(1), []).append(hw4e)
        for m in re.finditer(r"3f\s+\*([^*]+)\*", ent4e.from_3d):
            p4e_by_3f.setdefault(m.group(1), []).append(hw4e)
        for m in re.finditer(r"3d/3f\s+\*([^*]+)\*", ent4e.from_3d):
            p4e_by_3d.setdefault(m.group(1), []).append(hw4e)
            p4e_by_3f.setdefault(m.group(1), []).append(hw4e)

    rows: list[tuple[str, ...]] = []
    for hw1 in sorted(vocabs["part-1"].keys(), key=lambda x: x.lstrip("-")):
        ent1 = vocabs["part-1"][hw1]
        if not ent1.part_refs:
            continue

        r2a = ent1.part_refs.get("2a", "—")
        r2b = ent1.part_refs.get("2b", "—")
        r2c = ent1.part_refs.get("2c", "—")
        r2d = ent1.part_refs.get("2d", "—")

        r3a = vocabs["part-2a"][r2a].part_refs.get("3a", "—") if r2a in vocabs["part-2a"] else ("Ø" if r2a == "Ø" else "—")
        r3g = vocabs["part-2a"][r2a].part_refs.get("3g", "—") if r2a in vocabs["part-2a"] else ("Ø" if r2a == "Ø" else "—")
        r3b = vocabs["part-2b"][r2b].part_refs.get("3b", "—") if r2b in vocabs["part-2b"] else ("Ø" if r2b == "Ø" else "—")
        r3h = vocabs["part-2b"][r2b].part_refs.get("3h", "—") if r2b in vocabs["part-2b"] else ("Ø" if r2b == "Ø" else "—")
        r3c = vocabs["part-2c"][r2c].part_refs.get("3c", "—") if r2c in vocabs["part-2c"] else ("Ø" if r2c == "Ø" else "—")
        r3i = vocabs["part-2c"][r2c].part_refs.get("3i", "—") if r2c in vocabs["part-2c"] else ("Ø" if r2c == "Ø" else "—")
        r3e = vocabs["part-2d"][r2d].part_refs.get("3e", "—") if r2d in vocabs["part-2d"] else ("Ø" if r2d == "Ø" else "—")
        r3j = vocabs["part-2d"][r2d].part_refs.get("3j", "—") if r2d in vocabs["part-2d"] else ("Ø" if r2d == "Ø" else "—")

        r4a = vocabs["part-3a"][r3a].part_refs.get("4a", "—") if r3a in vocabs["part-3a"] else ("Ø" if r3a == "Ø" else "—")
        r4h = vocabs["part-3g"][r3g].part_refs.get("4h", "—") if r3g in vocabs["part-3g"] else ("Ø" if r3g == "Ø" else "—")
        r4b = vocabs["part-3b"][r3b].part_refs.get("4b", "—") if r3b in vocabs["part-3b"] else ("Ø" if r3b == "Ø" else "—")
        r4c = vocabs["part-3c"][r3c].part_refs.get("4c", "—") if r3c in vocabs["part-3c"] else ("Ø" if r3c == "Ø" else "—")
        r4i = vocabs["part-3i"][r3i].part_refs.get("4i", "—") if r3i in vocabs["part-3i"] else ("Ø" if r3i == "Ø" else "—")
        r4d = vocabs["part-3e"][r3e].part_refs.get("4d", "—") if r3e in vocabs["part-3e"] else ("Ø" if r3e == "Ø" else "—")
        r4j = vocabs["part-3j"][r3j].part_refs.get("4j", "—") if r3j in vocabs["part-3j"] else ("Ø" if r3j == "Ø" else "—")

        d3_forms: list[str] = []
        for f in p3d_by_2a.get(r2a, []) + p3d_by_2c.get(r2c, []):
            if f not in d3_forms:
                d3_forms.append(f)
        r3d = ", ".join(f"**{w}**" for w in d3_forms) if d3_forms else "—"

        f4_forms: list[str] = []
        for f in d3_forms:
            if f in vocabs["part-3d"]:
                ref = vocabs["part-3d"][f].part_refs.get("4f")
                if ref and ref != "Ø" and "merged" not in ref.lower() and ref not in f4_forms:
                    f4_forms.append(ref)
        r4f = ", ".join(f"**{w}**" for w in f4_forms) if f4_forms else "—"

        f3_forms: list[str] = []
        for f in p3f_by_2a.get(r2a, []) + p3f_by_2b.get(r2b, []):
            if f not in f3_forms:
                f3_forms.append(f)
        r3f = ", ".join(f"**{w}**" for w in f3_forms) if f3_forms else "—"

        g4_forms: list[str] = []
        for f in f3_forms:
            if f in vocabs["part-3f"]:
                ref = vocabs["part-3f"][f].part_refs.get("4g")
                if ref and ref != "Ø" and "merged" not in ref.lower() and ref not in g4_forms:
                    g4_forms.append(ref)
        r4g = ", ".join(f"**{w}**" for w in g4_forms) if g4_forms else "—"

        e4_forms: list[str] = []
        for f in d3_forms:
            for w in p4e_by_3d.get(f, []):
                if w not in e4_forms:
                    e4_forms.append(w)
        for f in f3_forms:
            for w in p4e_by_3f.get(f, []):
                if w not in e4_forms:
                    e4_forms.append(w)
        r4e = ", ".join(f"**{w}**" for w in e4_forms) if e4_forms else "—"

        def fmt(val: str) -> str:
            if val in ("—", "Ø"):
                return val
            if "merged" in val.lower():
                return f"*{val}*"
            return f"**{val}**"

        gloss = _extract_gloss(ent1.definition)
        rows.append((
            f"**{hw1}**", gloss,
            fmt(r2a), fmt(r3a), fmt(r4a), fmt(r3g), fmt(r4h),
            fmt(r2b), fmt(r3b), fmt(r4b), fmt(r3h),
            fmt(r2c), fmt(r3c), fmt(r4c), fmt(r3i), fmt(r4i),
            fmt(r2d), fmt(r3e), fmt(r4d), fmt(r3j), fmt(r4j),
            r3d, r4f, r3f, r4g, r4e,
        ))

    # Count unique evolved reflexes per column
    def count_present(col_idx: int) -> int:
        seen: set[str] = set()
        for r in rows:
            cell = r[col_idx]
            if cell in ("—", "Ø") or cell.startswith("*merged"):
                continue
            for part_w in cell.split(","):
                seen.add(part_w.strip())
        return len(seen)

    lines = [
        "# Cross-Family Cognate Table",
        "",
        "Auto-generated from `part-*/vocab.md` via `python3 tools/cognates.py --write`.",
        "",
        "Each row tracks a **Part 1** root across all four Generation 2 branches (`2a → 3a→4a / 3g→4h`, `2b → 3b→4b / 3h†`, `2c → 3c→4c / 3i→4i`, `2d → 3e→4d / 3j→4j`) and the contact lineages (`3d → 4f`, `3f → 4g`, `4e`).",
        "",
        "## Coverage Summary",
        "",
        "| Stage | Tracked Cognate Reflexes | Total Lemmas in Vocab |",
        "| :--- | ---: | ---: |",
        f"| **Part 1** | {len(rows)} | {sum(1 for e in vocabs['part-1'].values() if not e.see_target)} |",
        f"| **Part 2a** | {count_present(2)} | {sum(1 for e in vocabs['part-2a'].values() if not e.see_target)} |",
        f"| **Part 3a** | {count_present(3)} | {sum(1 for e in vocabs['part-3a'].values() if not e.see_target)} |",
        f"| **Part 4a** | {count_present(4)} | {sum(1 for e in vocabs['part-4a'].values() if not e.see_target)} |",
        f"| **Part 3g** | {count_present(5)} | {sum(1 for e in vocabs['part-3g'].values() if not e.see_target)} |",
        f"| **Part 4h** | {count_present(6)} | {sum(1 for e in vocabs['part-4h'].values() if not e.see_target)} |",
        f"| **Part 2b** | {count_present(7)} | {sum(1 for e in vocabs['part-2b'].values() if not e.see_target)} |",
        f"| **Part 3b** | {count_present(8)} | {sum(1 for e in vocabs['part-3b'].values() if not e.see_target)} |",
        f"| **Part 4b** | {count_present(9)} | {sum(1 for e in vocabs['part-4b'].values() if not e.see_target)} |",
        f"| **Part 3h †** *(extinct)* | {count_present(10)} | {sum(1 for e in vocabs['part-3h'].values() if not e.see_target)} |",
        f"| **Part 2c** | {count_present(11)} | {sum(1 for e in vocabs['part-2c'].values() if not e.see_target)} |",
        f"| **Part 3c** | {count_present(12)} | {sum(1 for e in vocabs['part-3c'].values() if not e.see_target)} |",
        f"| **Part 4c** | {count_present(13)} | {sum(1 for e in vocabs['part-4c'].values() if not e.see_target)} |",
        f"| **Part 3i** | {count_present(14)} | {sum(1 for e in vocabs['part-3i'].values() if not e.see_target)} |",
        f"| **Part 4i** | {count_present(15)} | {sum(1 for e in vocabs['part-4i'].values() if not e.see_target)} |",
        f"| **Part 2d** | {count_present(16)} | {sum(1 for e in vocabs['part-2d'].values() if not e.see_target)} |",
        f"| **Part 3e** | {count_present(17)} | {sum(1 for e in vocabs['part-3e'].values() if not e.see_target)} |",
        f"| **Part 4d** | {count_present(18)} | {sum(1 for e in vocabs['part-4d'].values() if not e.see_target)} |",
        f"| **Part 3j** | {count_present(19)} | {sum(1 for e in vocabs['part-3j'].values() if not e.see_target)} |",
        f"| **Part 4j** | {count_present(20)} | {sum(1 for e in vocabs['part-4j'].values() if not e.see_target)} |",
        f"| **Part 3d** *(Creole 2a+2c)* | {count_present(21)} | {sum(1 for e in vocabs['part-3d'].values() if not e.see_target)} |",
        f"| **Part 4f** *(Delta < 3d)* | {count_present(22)} | {sum(1 for e in vocabs['part-4f'].values() if not e.see_target)} |",
        f"| **Part 3f** *(Mixed 2a+2b)* | {count_present(23)} | {sum(1 for e in vocabs['part-3f'].values() if not e.see_target)} |",
        f"| **Part 4g** *(Gorge < 3f)* | {count_present(24)} | {sum(1 for e in vocabs['part-4g'].values() if not e.see_target)} |",
        f"| **Part 4e** *(Koine 3d+3f)* | {count_present(25)} | {sum(1 for e in vocabs['part-4e'].values() if not e.see_target)} |",
        "",
        "## Cognate Sets",
        "",
        "| Part 1 | Gloss (Part 1) | 2a | 3a | 4a | 3g | 4h | 2b | 3b | 4b | 3h† | 2c | 3c | 4c | 3i | 4i | 2d | 3e | 4d | 3j | 4j | 3d | 4f | 3f | 4g | 4e |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(r) + " |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate cognates.md across all 8 stages.")
    parser.add_argument("--write", action="store_true", help="Write output to cognates.md")
    args = parser.parse_args()

    md = build_cognates_md()
    if args.write:
        out = ROOT / "cognates.md"
        out.write_text(md, encoding="utf-8")
        print(f"Wrote {out} ({len(md.splitlines())} lines).")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
