#!/usr/bin/env python3
"""Repository-wide consistency, phonotactics, and SCA² auditor for onsa onsa onsa."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from sca import FamilySCA, ROOT

PARTS = [
    "part-1",
    "part-2a", "part-2b", "part-2c", "part-2d",
    "part-3a", "part-3b", "part-3c", "part-3d", "part-3e", "part-3f", "part-3g", "part-3h", "part-3i", "part-3j",
    "part-4a", "part-4b", "part-4c", "part-4d", "part-4e", "part-4f", "part-4g", "part-4h", "part-4i", "part-4j",
]

PART_REF_RE = re.compile(r"^\*part (2[a-d]|3[a-j]|4[a-j]):\*\s*(.+)$")
HEADWORD_RE = re.compile(r"^\*\*([^*]+)\*\*\s*$")
SEE_RE = re.compile(r"^\*see\*?\s+\*\*([^*]+)\*\*$")
FROM_3D_RE = re.compile(r"^\(from\s+(.+)\)$")
INFLECT_RE = re.compile(r"^\*(ergative|absolutive|abs\./acc\.|comparative|superlative|present|past|future|passive present|passive past|passive future):\*\s*\*\*([^*]+)\*\*")


@dataclass
class Entry:
    headword: str
    line: int
    lines: list[str] = field(default_factory=list)
    part_refs: dict[str, str] = field(default_factory=dict)
    see_target: str | None = None
    inflections: dict[str, str] = field(default_factory=dict)
    definition: str = ""
    from_3d: str | None = None


def parse_vocab(path: Path) -> dict[str, Entry]:
    """Parse a part-*/vocab.md file into a dict of headword -> Entry."""
    entries: dict[str, Entry] = {}
    current: Entry | None = None
    for idx, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            current = None
            continue
        m = HEADWORD_RE.match(line)
        if m:
            hw = m.group(1).replace(r"\-", "-").strip()
            current = Entry(headword=hw, line=idx)
            entries[hw] = current
            continue
        if current is None:
            continue
        current.lines.append(line)
        if pm := PART_REF_RE.match(line):
            target_part = pm.group(1)
            val = pm.group(2).strip()
            if "merged" in val.lower():
                current.part_refs[target_part] = val
            else:
                bm = re.search(r"\*\*([^*]+)\*\*", val)
                if bm:
                    current.part_refs[target_part] = bm.group(1).replace(r"\-", "-")
                elif "Ø" in val:
                    current.part_refs[target_part] = "Ø"
                else:
                    current.part_refs[target_part] = val
        elif sm := SEE_RE.match(line):
            target = sm.group(1).replace(r"\-", "-")
            if target not in ("Numbers", "Grammar", "Math"):
                current.see_target = target
        elif im := INFLECT_RE.match(line):
            current.inflections[im.group(1)] = im.group(2)
        elif fm := FROM_3D_RE.match(line):
            current.from_3d = fm.group(1)
        elif not current.definition and not line.startswith("*see"):
            current.definition = line
    return entries


def check_part1_phonotactics(word: str) -> str | None:
    """Validate a Part 1 single-word root against Phono rules in part-1/grammar.md."""
    if " " in word or word.startswith("-"):
        return None
    allowed_chars = set("aeioumnpktqswlj")
    bad = set(word) - allowed_chars
    if bad:
        return f"invalid chars {sorted(bad)}"
    # Syllabify: first (C)V(n), rest CV(n)
    vowels = "aeiou"
    cons = "mnptkqswlj"
    pat = re.compile(rf"^[{cons}]?[{vowels}]n?(?:[{cons}][{vowels}]n?)*$")
    if not pat.match(word):
        return "violates (C)V(n) + CV(n)* syllable structure"
    for dis in ("ji", "ti", "wo", "wu"):
        if dis in word:
            return f"contains disallowed syllable '{dis}'"
    if "nm" in word or "nn" in word:
        return "contains m/n after coda n"
    return None


def audit_repo(root: Path = ROOT, verbose: bool = False) -> tuple[list[str], list[str]]:
    """Run all audits; return (errors, warnings)."""
    sca = FamilySCA(root)
    vocabs = {p: parse_vocab(root / p / "vocab.md") for p in PARTS}

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Part 1 phonotactics
    for hw, ent in vocabs["part-1"].items():
        if err := check_part1_phonotactics(hw):
            warnings.append(f"[phonotactics] part-1 `{hw}` (L{ent.line}): {err}")

    # 2. Cross-reference existence & SCA² checks
    transitions = [
        ("part-1", "2a", "part-2a", sca.evolve_1_to_2a),
        ("part-1", "2b", "part-2b", sca.evolve_1_to_2b),
        ("part-1", "2c", "part-2c", sca.evolve_1_to_2c),
        ("part-1", "2d", "part-2d", sca.evolve_1_to_2d),
        ("part-2a", "3a", "part-3a", sca.evolve_2a_to_3a),
        ("part-2b", "3b", "part-3b", sca.evolve_2b_to_3b),
        ("part-2c", "3c", "part-3c", sca.evolve_2c_to_3c),
        ("part-2d", "3e", "part-3e", sca.evolve_2d_to_3e),
        ("part-2a", "3g", "part-3g", sca.evolve_2a_to_3g),
        ("part-2b", "3h", "part-3h", sca.evolve_2b_to_3h),
        ("part-2c", "3i", "part-3i", sca.evolve_2c_to_3i),
        ("part-2d", "3j", "part-3j", sca.evolve_2d_to_3j),
        ("part-3a", "4a", "part-4a", sca.evolve_3a_to_4a),
        ("part-3b", "4b", "part-4b", sca.evolve_3b_to_4b),
        ("part-3c", "4c", "part-4c", sca.evolve_3c_to_4c),
        ("part-3e", "4d", "part-4d", sca.evolve_3e_to_4d),
        ("part-3d", "4f", "part-4f", sca.evolve_3d_to_4f),
        ("part-3f", "4g", "part-4g", sca.evolve_3f_to_4g),
        ("part-3g", "4h", "part-4h", sca.evolve_3g_to_4h),
        ("part-3i", "4i", "part-4i", sca.evolve_3i_to_4i),
        ("part-3j", "4j", "part-4j", sca.evolve_3j_to_4j),
    ]
    for src_part, tag, dst_part, evolve_fn in transitions:
        for hw, ent in vocabs[src_part].items():
            if tag not in ent.part_refs:
                continue
            ref = ent.part_refs[tag]
            if ref == "Ø" or "merged" in ref or " " in ref:
                continue
            if ref not in vocabs[dst_part]:
                errors.append(
                    f"[broken-ref] {src_part} `{hw}` (L{ent.line}) -> {dst_part} `{ref}` not found"
                )
            if not hw.startswith("-") and " " not in hw:
                expected = evolve_fn(hw)
                if expected != ref:
                    warnings.append(
                        f"[sca-diff] {src_part} `{hw}` -> {dst_part}: doc=`{ref}`, sca=`{expected}`"
                    )

    # 3. Internal *see* links in all vocab files
    for part in PARTS:
        for hw, ent in vocabs[part].items():
            if ent.see_target and ent.see_target not in vocabs[part]:
                errors.append(
                    f"[broken-see] {part} `{hw}` (L{ent.line}) -> `*see {ent.see_target}*` missing"
                )
            # Check inflected forms also have index entries in 2a/3a
            if part in ("part-2a", "part-3a") and ent.inflections:
                for label, form in ent.inflections.items():
                    if form not in vocabs[part]:
                        warnings.append(
                            f"[missing-index] {part} `{hw}` {label} `{form}` has no lookup entry"
                        )

    # 4. Internal markdown links across all .md files
    link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
    for md in sorted(root.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        for m in link_re.finditer(text):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"[broken-link] {md.relative_to(root)} -> `{target}`")

    if verbose:
        print("Vocab entry counts:")
        for part in PARTS:
            real_entries = [e for e in vocabs[part].values() if not e.see_target]
            print(f"  {part:8s}: {len(vocabs[part]):4d} total ({len(real_entries):4d} lemmas)")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit the onsa onsa onsa repository.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Print summary stats")
    parser.add_argument("--show-warnings", action="store_true", help="Print all warnings")
    args = parser.parse_args()

    errors, warnings = audit_repo(verbose=args.verbose)
    print(f"Audit complete: {len(errors)} error(s), {len(warnings)} warning(s).")
    for e in errors:
        print("ERROR:", e)
    if args.show_warnings:
        for w in warnings:
            print("WARN:", w)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
