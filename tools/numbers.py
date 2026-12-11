#!/usr/bin/env python3
"""Binary numeral, surname-prestige, declension, and tally-glyph converter for onsa onsa onsa."""

from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

from sca import ROOT

PARTS = [
    "part-1",
    "part-2a", "part-2b", "part-2c", "part-2d",
    "part-3a", "part-3b", "part-3c", "part-3d", "part-3e", "part-3f", "part-3g", "part-3h", "part-3i", "part-3j",
    "part-4a", "part-4b", "part-4c", "part-4d", "part-4e", "part-4f", "part-4g", "part-4h", "part-4i", "part-4j",
]

# Power-of-two tables parsed straight from part-*/math-and-numbers.md
POW_RE = re.compile(r"^([a-z'áéíóúàèìòùâêîôûäöüűőãẽĩõũåāēīōū]+):?\s+2\^(\d+)(?:\s+\\-\\>\s+([a-z'áéíóúàèìòùâêîôûäöüāēīōū]+))?\s*$")
ZERO_RE = re.compile(r"^([a-z'áéíóúàèìòùâêîôûäöüűőãẽĩõũåāēīōū]+):\s+0\s*$")
LIST_ENTRY_RE = re.compile(r"^\*\s+(?:\*\*)?([^*\[\]]+?)(?:\*\*)?(?:\s+\[[^\]]+\]\([^)]+\)\s*(?:\*\*[^*]+\*\*)?)?\s+([a-z'áéíóúűőãẽĩõũåâêôüö -]+?)\s*$")


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for d in range(3, math.isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True


def parse_number_system(part: str, root: Path = ROOT) -> tuple[str, dict[int, tuple[str, str | None]], dict[str, str]]:
    """Return (zero_word, {exp: (full_word, abbr)}, {label_lower: form})."""
    path = root / part / "math-and-numbers.md"
    zero = "iwinwa"
    powers: dict[int, tuple[str, str | None]] = {}
    lookup: dict[str, str] = {}

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if zm := ZERO_RE.match(line):
            zero = zm.group(1)
            lookup["0"] = zero
        elif pm := POW_RE.match(line):
            word, exp, abbr = pm.group(1), int(pm.group(2)), pm.group(3)
            powers[exp] = (word, abbr)
            lookup[str(1 << exp)] = word
        elif line.startswith("* "):
            # Parse markdown bullet entries like `* **42** ujokiqi` or `* **π** ataka`
            body = line[2:].strip()
            # Named link constant: * [Apéry's constant](...) lesanqonku
            lm = re.match(r"^\[([^\]]+)\]\([^)]+\)\s*(?:\*\*\(([^)]+)\)\*\*)?\s+(.+)$", body)
            if lm:
                name, sym, form = lm.group(1).strip(), lm.group(2), lm.group(3).strip()
                form_clean = form.split("(")[0].split(r"\-\>")[-1].strip()
                lookup[name.lower()] = form_clean
                if sym:
                    lookup[sym.lower()] = form_clean
                continue
            bm = re.match(r"^\*\*([^*]+)\*\*\s+(.+)$", body)
            if bm:
                key = bm.group(1).replace(r"\-", "-").strip()
                rest = bm.group(2).strip()
                # If arrow `-> form` is present, take final form
                if r"\-\>" in rest:
                    form_clean = rest.split(r"\-\>")[-1].strip()
                else:
                    form_clean = re.sub(r"\s*\([^)]*\)", "", rest).strip()
                lookup[key.lower()] = form_clean
                # Useful ASCII aliases
                aliases = {
                    "π": ["pi"],
                    "φ ((1+√5)/2)": ["phi", "φ"],
                    "-φ": ["-phi"],
                    "√2": ["sqrt(2)", "sqrt2"],
                    "-√2": ["-sqrt(2)", "-sqrt2"],
                    "√3": ["sqrt(3)", "sqrt3"],
                    "-√3": ["-sqrt(3)", "-sqrt3"],
                    "√5": ["sqrt(5)", "sqrt5"],
                    "∛2": ["cbrt(2)", "cbrt2"],
                    "½": ["1/2"],
                    "-½": ["-1/2"],
                    "⅓": ["1/3"],
                    "-⅓": ["-1/3"],
                    "⅔": ["2/3"],
                    "¼": ["1/4"],
                    "¾": ["3/4"],
                    "⅛": ["1/8"],
                    "⅙": ["1/6"],
                    "⅕": ["1/5"],
                    "ζ(2) (π²/6)": ["zeta(2)"],
                    "i (√-1)": ["i"],
                    "-i": ["-i"],
                }
                for al in aliases.get(key.lower(), []):
                    lookup[al] = form_clean
    return zero, powers, lookup


def compose_integer(part: str, n: int, zero: str, powers: dict[int, tuple[str, str | None]], lookup: dict[str, str]) -> str:
    """Format any integer in [-131071, 131071] for the given language stage."""
    key = str(n)
    if key in lookup:
        return lookup[key]
    if n < 0:
        pos = compose_integer(part, -n, zero, powers, lookup)
        neg_word = {
            "part-1": "neka", "part-2a": "nega", "part-2b": "neka", "part-2c": "neka", "part-2d": "nexa",
            "part-3a": "nega", "part-3b": "nega", "part-3c": "neka", "part-3d": "nega", "part-3e": "neha", "part-3f": "neka", "part-3g": "nega", "part-3h": "neka", "part-3i": "neka", "part-3j": "neka",
            "part-4a": "nega", "part-4b": "nega", "part-4c": "neka", "part-4d": "nea", "part-4e": "nega", "part-4f": "nega", "part-4g": "neka", "part-4h": "nega", "part-4i": "ne'a", "part-4j": "neka",
        }[part]
        return f"{neg_word} {pos}"
    if n == 0:
        return zero

    max_exp = max(powers.keys()) if powers else 16
    bits = [e for e in sorted(powers.keys(), reverse=True) if n & (1 << e)]
    covered = sum(1 << e for e in bits)
    if covered != n:
        return f"(exceeds listed powers up to 2^{max_exp})"
    if len(bits) == 1:
        return powers[bits[0]][0]

    # Analytic branches (2c, 3c, 3d, 3i, 4c, 4e, 4f, 4i) juxtapose full power words above 16
    if part in ("part-2c", "part-3c", "part-3d", "part-3i", "part-4c", "part-4e", "part-4f", "part-4i"):
        return " ".join(powers[e][0] for e in bits)

    # Agglutinative branches: use abbreviations
    chunks: list[str] = []
    for e in bits:
        word, abbr = powers[e]
        chunks.append(abbr if abbr else word)
    # Apply Stage 2a/3a/3g/4a/4h iconic `jose -> swe` fusion when both 32 and 16 appear
    joined = "".join(chunks)
    if part in ("part-2a", "part-3g"):
        joined = joined.replace("jose", "swe")
    elif part in ("part-3a", "part-4a", "part-4h"):
        joined = joined.replace("yose", "swe")
    return joined


def decline_3a(stem: str) -> tuple[str, str, str]:
    """Return (class_label, ergative, abs_acc) for a Part 3a noun/surname."""
    if " " in stem:
        parts = stem.split()
        cls, erg, ab = decline_3a(parts[-1])
        prefix = " ".join(parts[:-1]) + " "
        return cls, prefix + erg, prefix + ab

    nasal_map = {"ã": "a", "ẽ": "e", "õ": "o"}
    last = stem[-1]
    if last in nasal_map:
        base = stem[:-1] + nasal_map[last]
        return "Class II (nasal)", base + "vi", base + "gõ"
    if last == "a":
        return "Class I (oral)", stem + "bi", stem[:-1] + "ákõ"
    if last == "i":
        return "Class I (oral)", stem + "bi", stem[:-1] + "ekõ"
    if last == "u":
        return "Class I (oral)", stem + "bi", stem[:-1] + "okõ"
    if last in "eoá":
        return "Class I (oral)", stem + "bi", stem + "kõ"
    return "Class I (cons.)", stem + "pi", stem + "kõ"


def render_binary_tally(n: int) -> list[str]:
    """Render an integer 0..255 in the 8-bit onsa-onsa-onsa binary tally glyph (4 lines ASCII).

    Central vertical spine (│) splits left (bits 4..7, values 16..128) and right (bits 0..3, values 1..8)
    from bottom to top:
      Row 0 (top):    bit 7 (128) | bit 3 (8)
      Row 1:          bit 6 (64)  | bit 2 (4)
      Row 2:          bit 5 (32)  | bit 1 (2)
      Row 3 (bottom): bit 4 (16)  | bit 0 (1)
    Zero is rendered as an empty diamond / crossed spine (◇).
    """
    if n == 0:
        return ["  │  ", "  ◇  ", "  │  ", "  ┴  "]
    if n < 0:
        rows = render_binary_tally(-n)
        return ["──┬──"] + rows
    if n > 255:
        # Multi-byte: high byte left, low byte right
        hi = render_binary_tally(n >> 8)
        lo = render_binary_tally(n & 0xFF)
        return [f"{a}  {b}" for a, b in zip(hi, lo)]

    rows: list[str] = []
    for row_idx, (left_bit, right_bit) in enumerate([(7, 3), (6, 2), (5, 1), (4, 0)]):
        l_on = bool(n & (1 << left_bit))
        r_on = bool(n & (1 << right_bit))
        left = "══" if l_on else "  "
        right = "══" if r_on else "  "
        spine = "╬" if (l_on and r_on) else ("╣" if l_on else ("╠" if r_on else "│"))
        rows.append(f"{left}{spine}{right}")
    return rows


def surname_prestige(query: str, int_val: int | None) -> str:
    if int_val is not None:
        if int_val == 0:
            return "Outlier — Ascetic / Monastic renunciation of rank (House 0)"
        if int_val > 0:
            tags = ["Tier 1 — Natural number (Old aristocratic house)"]
            if (int_val & (int_val - 1)) == 0:
                tags.append("Power of two (Supreme prestige)")
            if is_prime(int_val):
                tags.append("Prime number (kenwi/kenü nobility; 3b auspicious omen)")
            return " · ".join(tags)
        return "Tier 2 — Negative integer (Scholarly / merchant house)"
    q = query.lower()
    if q in ("i", "-i"):
        return "Outlier — Non-real number (Poets, philosophers, off the real ladder)"
    if "/" in q:
        return "Tier 2 — Simple rational (Merchant / artisan house)"
    if any(k in q for k in ("sqrt", "cbrt", "√", "∛", "phi", "φ")):
        return "Tier 3 — Algebraic root (Closed-form middling house)"
    return "Tier 4 — Named transcendental / analytic constant (Mathematician house)"


def convert(query: str) -> None:
    int_val: int | None = None
    try:
        int_val = int(query)
    except ValueError:
        pass

    print(f"=== {query} ===")
    print(f"Prestige: {surname_prestige(query, int_val)}")
    if int_val is not None:
        print(f"Binary:   {'-' if int_val < 0 else ''}0b{abs(int_val):b}")
        if int_val > 0 and int_val >= 48:
            crates, rem = divmod(int_val, 48)
            print(f"3d Trade: {crates} swe (crate of 48)" + (f" + {rem}" if rem else ""))
    print()

    for part in PARTS:
        zero, powers, lookup = parse_number_system(part)
        if int_val is not None:
            form = compose_integer(part, int_val, zero, powers, lookup)
        else:
            form = lookup.get(query.lower(), "(not listed in math-and-numbers.md)")
        extra = ""
        if part == "part-3a" and form and not form.startswith("("):
            cls, erg, ab = decline_3a(form)
            extra = f"  [{cls}: erg. {erg}, abs./acc. {ab}]"
        elif part == "part-3c" and int_val is not None and is_prime(int_val):
            extra = f"  [Noble title: kenü {form}]"
        elif part == "part-3b" and int_val is not None and is_prime(int_val):
            extra = "  [kenvi — auspicious prime clan]"
        elif part == "part-3e" and int_val is not None and int_val > 0:
            extra = f"  [with abstract classifier: {form} zo]"
        elif part == "part-3f" and int_val == 48:
            extra = "  [market bale/crate: swe]"
        elif part == "part-4c" and int_val is not None and is_prime(int_val):
            extra = f"  [Noble title: keni {form}]"
        elif part == "part-4d" and int_val is not None and int_val > 0 and not form.startswith("("):
            extra = f"  [with classifier: {form} zo]"
        elif part == "part-4e" and int_val == 48:
            extra = "  [shipping crate: swe]"
        elif part == "part-4f" and int_val == 48:
            extra = "  [delta container: swe]"
        elif part == "part-4g" and int_val == 48:
            extra = "  [gorge freight crate: sve]"
        elif part == "part-4h" and int_val == 48:
            extra = "  [southern folio batch: swe]"
        elif part == "part-4i" and int_val is not None and is_prime(int_val):
            extra = f"  [Prime shell-cord: 'enu {form}]"
        elif part == "part-4j" and int_val == 64:
            extra = "  [rail-banner block: hôviwin]"
        print(f"  {part:7s}: {form}{extra}")

    if int_val is not None and -255 <= int_val <= 65535:
        print("\nBinary Tally Glyph (8-bit spine):")
        for r in render_binary_tally(int_val):
            print("  " + r)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert integers or named constants across all 25 onsa onsa onsa stages."
    )
    parser.add_argument("values", nargs="+", help="Integer (e.g. 42, 7, 100) or constant (e.g. pi, phi, sqrt(2), 1/2)")
    args = parser.parse_args()
    for i, val in enumerate(args.values):
        if i:
            print()
        convert(val)
    return 0


if __name__ == "__main__":
    sys.exit(main())
