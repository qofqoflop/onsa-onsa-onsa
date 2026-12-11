#!/usr/bin/env python3
"""SCA² sound-change applier and orthography converter for the onsa onsa onsa family.

Parses the live `**START SCA²**` ... `**END SCA²**` rule blocks directly from
`part-*/grammar.md` so the tooling always stays in sync with the documentation.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class SCABlock:
    categories: dict[str, list[str]] = field(default_factory=dict)
    rewrites: list[tuple[str, str]] = field(default_factory=list)
    rules: list[tuple[str, str, str, str | None]] = field(default_factory=list)


def _unescape_md(line: str) -> str:
    """Remove Markdown backslash escapes used in grammar.md."""
    return re.sub(r"\\([\\_*`\[\]#|>])", r"\1", line).strip()


def parse_sca_block(grammar_path: Path) -> SCABlock:
    """Extract and parse the START SCA² ... END SCA² block from a grammar.md file."""
    text = grammar_path.read_text(encoding="utf-8")
    m = re.search(r"\*\*START SCA²\*\*(.*?)\*\*END SCA²\*\*", text, re.S)
    if not m:
        raise ValueError(f"No SCA² block found in {grammar_path}")

    block = SCABlock()
    for raw in m.group(1).splitlines():
        line = _unescape_md(raw)
        if not line:
            continue
        if "|" in line and "/" not in line:
            left, right = line.split("|", 1)
            block.rewrites.append((left.strip(), right.strip()))
        elif "=" in line and "/" not in line:
            name, vals = line.split("=", 1)
            block.categories[name.strip()] = _tokenize_category(vals.strip())
        elif "/" in line:
            parts = line.split("/")
            if len(parts) == 3:
                src, dst, env = parts
                exc = None
            elif len(parts) == 4:
                src, dst, env, exc = parts
            else:
                raise ValueError(f"Malformed SCA² rule in {grammar_path}: {line}")
            block.rules.append((src, dst, env, exc))
    return block


def _tokenize_category(vals: str) -> list[str]:
    """Tokenize an SCA² category string, keeping combining marks/length attached."""
    tokens: list[str] = []
    i = 0
    while i < len(vals):
        ch = vals[i]
        tok = ch
        i += 1
        while i < len(vals) and vals[i] in ("ː", "ʰ", "\u0303"):
            tok += vals[i]
            i += 1
        tokens.append(tok)
    return tokens


def _expand_pattern(pat: str, categories: dict[str, list[str]]) -> str:
    """Convert an SCA² match/environment subpattern into a regex fragment."""
    out: list[str] = []
    i = 0
    while i < len(pat):
        ch = pat[i]
        if ch == "…":
            out.append(".*")
            i += 1
        elif ch == "#":
            # Handled at boundary level
            out.append("#")
            i += 1
        elif ch == "[":
            end = pat.index("]", i)
            inner = pat[i + 1 : end]
            alts = _tokenize_category(inner)
            out.append("(?:" + "|".join(re.escape(a) for a in alts) + ")")
            i = end + 1
        elif ch in categories:
            alts = sorted(categories[ch], key=len, reverse=True)
            out.append("(?:" + "|".join(re.escape(a) for a in alts) + ")")
            i += 1
        else:
            # Keep combining marks attached
            tok = ch
            i += 1
            while i < len(pat) and pat[i] in ("ː", "ʰ", "\u0303"):
                tok += pat[i]
                i += 1
            out.append(re.escape(tok))
    return "".join(out)


def _apply_rule(
    word: str,
    src: str,
    dst: str,
    env: str,
    exc: str | None,
    categories: dict[str, list[str]],
) -> str:
    """Apply a single SCA² rule to a phonological string."""
    if "_" not in env:
        return word
    before_env, after_env = env.split("_", 1)

    # Check if src and dst have corresponding category replacements (e.g. Vn/Ṽ or P/B or R/L)
    src_tokens: list[tuple[str, bool]] = []
    i = 0
    while i < len(src):
        ch = src[i]
        if ch == "[":
            end = src.index("]", i)
            src_tokens.append((src[i : end + 1], False))
            i = end + 1
        elif ch in categories:
            src_tokens.append((ch, True))
            i += 1
        else:
            tok = ch
            i += 1
            while i < len(src) and src[i] in ("ː", "ʰ", "\u0303"):
                tok += src[i]
                i += 1
            src_tokens.append((tok, False))

    dst_tokens: list[tuple[str, bool]] = []
    i = 0
    while i < len(dst):
        ch = dst[i]
        if ch in categories:
            dst_tokens.append((ch, True))
            i += 1
        else:
            tok = ch
            i += 1
            while i < len(dst) and dst[i] in ("ː", "ʰ", "\u0303"):
                tok += dst[i]
                i += 1
            dst_tokens.append((tok, False))

    # Build match regex for src with capture groups for any category slots
    src_parts: list[str] = []
    cat_slots: list[str] = []
    for tok, is_cat in src_tokens:
        if is_cat:
            alts = sorted(categories[tok], key=len, reverse=True)
            src_parts.append("(" + "|".join(re.escape(a) for a in alts) + ")")
            cat_slots.append(tok)
        elif tok.startswith("[") and tok.endswith("]"):
            alts = _tokenize_category(tok[1:-1])
            src_parts.append("(?:" + "|".join(re.escape(a) for a in alts) + ")")
        else:
            src_parts.append(re.escape(tok))
    src_re = re.compile("".join(src_parts))

    # Build before / after environment regexes
    b_start = before_env.startswith("#")
    b_body = _expand_pattern(before_env[1:] if b_start else before_env, categories)
    before_re = re.compile(("^" if b_start else "") + b_body + "$")

    a_end = after_env.endswith("#")
    a_body = _expand_pattern(after_env[:-1] if a_end else after_env, categories)
    after_re = re.compile("^" + a_body + ("$" if a_end else ""))

    # Scan left-to-right, evaluating environments against the current string
    out: list[str] = []
    pos = 0
    while pos <= len(word):
        m = src_re.match(word, pos)
        if m and m.end() > m.start():
            prefix = word[: m.start()]
            suffix = word[m.end() :]
            if before_re.search(prefix) and after_re.search(suffix):
                # Build replacement
                rep: list[str] = []
                slot_idx = 0
                for tok, is_cat in dst_tokens:
                    if is_cat:
                        # Map index from corresponding source category
                        src_cat = cat_slots[slot_idx]
                        matched_val = m.group(slot_idx + 1)
                        idx = categories[src_cat].index(matched_val)
                        rep.append(categories[tok][idx])
                        slot_idx += 1
                    else:
                        rep.append(tok)
                out.append("".join(rep))
                pos = m.end()
                continue
        if pos < len(word):
            out.append(word[pos])
        pos += 1
    return "".join(out)


def run_sca(word: str, block: SCABlock) -> str:
    """Run all rules and post-rewrites of an SCA² block on a phonological string."""
    cur = word
    for src, dst, env, exc in block.rules:
        cur = _apply_rule(cur, src, dst, env, exc, block.categories)
    for left, right in block.rewrites:
        cur = cur.replace(left, right)
    return cur


# --- Orthography <-> IPA converters per stage ---

def ipa_to_ortho_2a(ipa: str) -> str:
    # Order matters: longest / combining sequences first
    repl = [
        ("ɑ̃", "ãã"),
        ("ɲ", "nn"),
        ("ʃ", "ss"),
        ("ɑ", "aa"),
        ("ɢ", "qg"),
        ("ʎ", "ll"),
        ("β", "pp"),
        ("ð", "tt"),
        ("ɣ", "kk"),
        ("ʁ", "qq"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ortho_2a_to_ipa(ortho: str) -> str:
    repl = [
        ("ãã", "ɑ̃"),
        ("nn", "ɲ"),
        ("ss", "ʃ"),
        ("aa", "ɑ"),
        ("qg", "ɢ"),
        ("ll", "ʎ"),
        ("pp", "β"),
        ("tt", "ð"),
        ("kk", "ɣ"),
        ("qq", "ʁ"),
    ]
    s = ortho
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_2b(ipa: str) -> str:
    repl = [
        ("ɑː", "ââ"),
        ("ɛː", "êê"),
        ("ɔː", "ôô"),
        ("aː", "aa"),
        ("eː", "ee"),
        ("iː", "ii"),
        ("oː", "oo"),
        ("uː", "uu"),
        ("ɑ", "â"),
        ("ɛ", "ê"),
        ("ɔ", "ô"),
        ("ɲ", "nj"),
        ("pʰ", "ph"),
        ("tʰ", "th"),
        ("kʰ", "kh"),
        ("tʃ", "ch"),
        ("χ", "q"),
        ("ɾ", "r"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ortho_2b_to_ipa(ortho: str) -> str:
    s = ortho.replace("'", "")
    repl = [
        ("ââ", "ɑː"),
        ("êê", "ɛː"),
        ("ôô", "ɔː"),
        ("aa", "aː"),
        ("ee", "eː"),
        ("ii", "iː"),
        ("oo", "oː"),
        ("uu", "uː"),
        ("â", "ɑ"),
        ("ê", "ɛ"),
        ("ô", "ɔ"),
        ("nj", "ɲ"),
        ("ph", "pʰ"),
        ("th", "tʰ"),
        ("kh", "kʰ"),
        ("ch", "tʃ"),
        ("q", "χ"),
        ("r", "ɾ"),
    ]
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_2c(ipa: str) -> str:
    repl = [
        ("dʒ", "j"),
        ("ʒ", "zh"),
        ("ʃ", "sh"),
        ("ŋg", "ngg"),
        ("ŋ", "ng"),
        ("ʔ", "'"),
        ("y", "ü"),
        ("ø", "ö"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ortho_2c_to_ipa(ortho: str) -> str:
    repl = [
        ("ngg", "ŋg"),
        ("ng", "ŋ"),
        ("zh", "ʒ"),
        ("sh", "ʃ"),
        ("j", "J"),  # matches SCA² placeholder in part-3c
        ("'", "ʔ"),
        ("ü", "y"),
        ("ö", "ø"),
    ]
    s = ortho
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3a(ipa: str) -> str:
    repl = [
        ("tʃ", "ch"),
        ("ʃ", "sh"),
        ("ɲ", "ñ"),
        ("j", "y"),
        ("aː", "á"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3b(ipa: str) -> str:
    repl = [
        ("θ", "th"),
        ("x", "kh"),
        ("χ", "q"),
        ("ʃ", "sh"),
        ("ɲ", "ñ"),
        ("j", "y"),
        ("ɾ", "r"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3c(ipa: str) -> str:
    repl = [
        ("dʒ", "j"),
        ("ʒ", "zh"),
        ("ʃ", "sh"),
        ("ŋ", "ng"),
        ("y", "ü"),
        ("ø", "ö"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_2d(ipa: str) -> str:
    repl = [
        ("ʃ", "sh"),
        ("θ", "th"),
        ("ʔ", "'"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ortho_2d_to_ipa(ortho: str) -> str:
    repl = [
        ("sh", "ʃ"),
        ("th", "θ"),
        ("'", "ʔ"),
    ]
    s = ortho
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3e(ipa: str) -> str:
    repl = [
        ("ʣ", "dz"),
        ("ʃ", "sh"),
        ("ʒ", "zh"),
        ("θ", "th"),
        ("ð", "dh"),
        ("j", "y"),
    ]
    s = ipa
    for src, dst in repl:
        s = s.replace(src, dst)
    return s


def ortho_3a_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("ch", "tʃ"), ("sh", "ʃ"), ("ñ", "ɲ"), ("y", "j"), ("á", "aː")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4a(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʦ", "ts"), ("ʃ", "sh"), ("ɲ", "ny"), ("j", "y"), ("ɔ", "ò"), ("æ", "ä"), ("ɛ", "è"), ("œ", "ö")]:
        s = s.replace(src, dst)
    return s


def ortho_3b_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("th", "θ"), ("kh", "x"), ("q", "χ"), ("sh", "ʃ"), ("ñ", "ɲ"), ("y", "j")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4b(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʃ", "sh"), ("ɲ", "ny"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def ortho_3c_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("ng", "ŋ"), ("zh", "ʒ"), ("sh", "ʃ"), ("j", "J"), ("ü", "y"), ("ö", "ø")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4c(ipa: str) -> str:
    s = ipa
    for src, dst in [("dʒ", "j"), ("ʃ", "sh"), ("ŋ", "ng")]:
        s = s.replace(src, dst)
    return s


def ortho_3e_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("dz", "ʣ"), ("sh", "ʃ"), ("zh", "ʒ"), ("th", "θ"), ("dh", "ð"), ("y", "j")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4d(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʃ", "sh"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def level_3f_to_4e(ortho_3f: str) -> str:
    s = ortho_3f
    for src, dst in [("aa", "a"), ("ee", "e"), ("ii", "i"), ("oo", "o"), ("uu", "u"), ("ph", "f"), ("th", "t"), ("kh", "k"), ("ts", "s")]:
        s = s.replace(src, dst)
    return s


def ortho_3d_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("ch", "tʃ"), ("sh", "ʃ"), ("ny", "ɲ"), ("ly", "ʎ"), ("ng", "ŋ"), ("j", "dʒ"), ("y", "j")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4f(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʣ", "dz"), ("ʃ", "sh"), ("ʒ", "zh"), ("ɲ", "ny"), ("ʎ", "ly"), ("ŋ", "ng"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def ortho_3f_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("ph", "pʰ"), ("th", "tʰ"), ("kh", "kʰ"), ("ch", "tʃ"), ("sh", "ʃ"), ("ny", "ɲ"), ("ly", "ʎ"), ("y", "j")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4g(ipa: str) -> str:
    s = ipa
    for src, dst in [("θ", "th"), ("ʃ", "sh"), ("ɲ", "ny"), ("ʎ", "ly"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3g(ipa: str) -> str:
    s = ipa
    for src, dst in [("ð", "dh"), ("ɣ", "gh"), ("ɲ", "ny"), ("ʎ", "ly"), ("ʃ", "sh")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3h(ipa: str) -> str:
    s = ipa
    for src, dst in [("pʰ", "ph"), ("tʰ", "th"), ("kʰ", "kh"), ("ɲ", "ny"), ("ʃ", "sh"), ("ɾ", "r")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3i(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʔ", "'"), ("ŋ", "ng"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_3j(ipa: str) -> str:
    return ipa


def ortho_3g_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("tj", "c"), ("dh", "ð"), ("gh", "ɣ"), ("sh", "ʃ"), ("ny", "ɲ"), ("ly", "ʎ")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4h(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʃ", "sh"), ("ɲ", "ny"), ("ŋ", "ng"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def ortho_3i_to_ipa(ortho: str) -> str:
    s = ortho
    for src, dst in [("ng", "ŋ"), ("'", "ʔ"), ("y", "j")]:
        s = s.replace(src, dst)
    return s


def ipa_to_ortho_4i(ipa: str) -> str:
    s = ipa
    for src, dst in [("ʔ", "'"), ("ŋ", "ng"), ("j", "y")]:
        s = s.replace(src, dst)
    return s


def ortho_3j_to_ipa(ortho: str) -> str:
    return ortho


def ipa_to_ortho_4j(ipa: str) -> str:
    s = ipa
    for src, dst in [("ɣ", "gh"), ("x", "kh")]:
        s = s.replace(src, dst)
    return s


def level_2a_to_3f(ortho_2a: str) -> str:
    """Apply Part 3f phonological leveling rules to a Part 2a orthographic form."""
    return level_2a_to_3d(ortho_2a)


def level_2b_to_3f(ortho_2b: str) -> str:
    """Apply Part 3f phonological leveling rules to a Part 2b orthographic form."""
    s = ortho_2b.replace("'", "")
    for src, dst in [
        ("ââ", "aa"),
        ("êê", "ee"),
        ("ôô", "oo"),
        ("â", "a"),
        ("ê", "e"),
        ("ô", "o"),
        ("q", "kh"),
        ("nj", "ny"),
    ]:
        s = s.replace(src, dst)
    return s


def level_2a_to_3d(ortho_2a: str) -> str:
    """Apply Part 3d phonological leveling rules to a Part 2a orthographic form."""
    s = ortho_2a
    # 1. nasal vowels unpack into vowel + n
    for src, dst in [
        ("ãã", "an"),
        ("ã", "an"),
        ("ẽ", "en"),
        ("ĩ", "in"),
        ("õ", "on"),
        ("ũ", "un"),
    ]:
        s = s.replace(src, dst)
    # 2. fricatives
    for src, dst in [("pp", "v"), ("tt", "d"), ("kk", "g"), ("qq", "r")]:
        s = s.replace(src, dst)
    # 3. palatals / postalveolars
    for src, dst in [("c", "ch"), ("ss", "sh"), ("nn", "ny"), ("ll", "ly")]:
        s = s.replace(src, dst)
    # 4. uvulars & backed a
    for src, dst in [("qg", "g"), ("q", "k"), ("aa", "a")]:
        s = s.replace(src, dst)
    # 5. common cluster simplifications noted in grammar.md
    s = s.replace("j", "y")
    return s


def level_2c_to_3d(ortho_2c: str) -> str:
    """Apply Part 3d phonological leveling rules to a Part 2c orthographic form."""
    s = ortho_2c
    # 1. front-rounded vowels unround
    s = s.replace("ü", "i").replace("ö", "e")
    # 2. glottal stop -> h word-initially, ∅ elsewhere
    if s.startswith("'"):
        s = "h" + s[1:]
    s = s.replace("'", "")
    # 3. zh -> j, ngg -> ng
    s = s.replace("zh", "j").replace("ngg", "ng")
    return s


class FamilySCA:
    """Loads all SCA² rule blocks from the repository and evolves words across stages."""

    def __init__(self, root: Path = ROOT) -> None:
        self.root = root
        self.blocks = {
            "2a": parse_sca_block(root / "part-2a" / "grammar.md"),
            "2b": parse_sca_block(root / "part-2b" / "grammar.md"),
            "2c": parse_sca_block(root / "part-2c" / "grammar.md"),
            "2d": parse_sca_block(root / "part-2d" / "grammar.md"),
            "3a": parse_sca_block(root / "part-3a" / "grammar.md"),
            "3b": parse_sca_block(root / "part-3b" / "grammar.md"),
            "3c": parse_sca_block(root / "part-3c" / "grammar.md"),
            "3e": parse_sca_block(root / "part-3e" / "grammar.md"),
            "3g": parse_sca_block(root / "part-3g" / "grammar.md"),
            "3h": parse_sca_block(root / "part-3h" / "grammar.md"),
            "3i": parse_sca_block(root / "part-3i" / "grammar.md"),
            "3j": parse_sca_block(root / "part-3j" / "grammar.md"),
            "4a": parse_sca_block(root / "part-4a" / "grammar.md"),
            "4b": parse_sca_block(root / "part-4b" / "grammar.md"),
            "4c": parse_sca_block(root / "part-4c" / "grammar.md"),
            "4d": parse_sca_block(root / "part-4d" / "grammar.md"),
            "4f": parse_sca_block(root / "part-4f" / "grammar.md"),
            "4g": parse_sca_block(root / "part-4g" / "grammar.md"),
            "4h": parse_sca_block(root / "part-4h" / "grammar.md"),
            "4i": parse_sca_block(root / "part-4i" / "grammar.md"),
            "4j": parse_sca_block(root / "part-4j" / "grammar.md"),
        }

    def evolve_1_to_2a(self, p1: str) -> str:
        return ipa_to_ortho_2a(run_sca(p1, self.blocks["2a"]))

    def evolve_1_to_2b(self, p1: str) -> str:
        return ipa_to_ortho_2b(run_sca(p1, self.blocks["2b"]))

    def evolve_1_to_2c(self, p1: str) -> str:
        return ipa_to_ortho_2c(run_sca(p1, self.blocks["2c"]))

    def evolve_1_to_2d(self, p1: str) -> str:
        return ipa_to_ortho_2d(run_sca(p1, self.blocks["2d"]))

    def evolve_2a_to_3a(self, p2a: str) -> str:
        return ipa_to_ortho_3a(run_sca(ortho_2a_to_ipa(p2a), self.blocks["3a"]))

    def evolve_2b_to_3b(self, p2b: str) -> str:
        return ipa_to_ortho_3b(run_sca(ortho_2b_to_ipa(p2b), self.blocks["3b"]))

    def evolve_2c_to_3c(self, p2c: str) -> str:
        return ipa_to_ortho_3c(run_sca(ortho_2c_to_ipa(p2c), self.blocks["3c"]))

    def evolve_2d_to_3e(self, p2d: str) -> str:
        return ipa_to_ortho_3e(run_sca(ortho_2d_to_ipa(p2d), self.blocks["3e"]))

    def evolve_2a_to_3g(self, p2a: str) -> str:
        return ipa_to_ortho_3g(run_sca(ortho_2a_to_ipa(p2a), self.blocks["3g"]))

    def evolve_2b_to_3h(self, p2b: str) -> str:
        return ipa_to_ortho_3h(run_sca(ortho_2b_to_ipa(p2b), self.blocks["3h"]))

    def evolve_2c_to_3i(self, p2c: str) -> str:
        return ipa_to_ortho_3i(run_sca(ortho_2c_to_ipa(p2c), self.blocks["3i"]))

    def evolve_2d_to_3j(self, p2d: str) -> str:
        return ipa_to_ortho_3j(run_sca(ortho_2d_to_ipa(p2d), self.blocks["3j"]))

    def evolve_3a_to_4a(self, p3a: str) -> str:
        return ipa_to_ortho_4a(run_sca(ortho_3a_to_ipa(p3a), self.blocks["4a"]))

    def evolve_3b_to_4b(self, p3b: str) -> str:
        return ipa_to_ortho_4b(run_sca(ortho_3b_to_ipa(p3b), self.blocks["4b"]))

    def evolve_3c_to_4c(self, p3c: str) -> str:
        return ipa_to_ortho_4c(run_sca(ortho_3c_to_ipa(p3c), self.blocks["4c"]))

    def evolve_3e_to_4d(self, p3e: str) -> str:
        return ipa_to_ortho_4d(run_sca(ortho_3e_to_ipa(p3e), self.blocks["4d"]))

    def evolve_3d_to_4f(self, p3d: str) -> str:
        return ipa_to_ortho_4f(run_sca(ortho_3d_to_ipa(p3d), self.blocks["4f"]))

    def evolve_3f_to_4g(self, p3f: str) -> str:
        return ipa_to_ortho_4g(run_sca(ortho_3f_to_ipa(p3f), self.blocks["4g"]))

    def evolve_3g_to_4h(self, p3g: str) -> str:
        return ipa_to_ortho_4h(run_sca(ortho_3g_to_ipa(p3g), self.blocks["4h"]))

    def evolve_3i_to_4i(self, p3i: str) -> str:
        return ipa_to_ortho_4i(run_sca(ortho_3i_to_ipa(p3i), self.blocks["4i"]))

    def evolve_3j_to_4j(self, p3j: str) -> str:
        return ipa_to_ortho_4j(run_sca(ortho_3j_to_ipa(p3j), self.blocks["4j"]))

    def evolve_all(self, p1: str) -> dict[str, str]:
        p2a = self.evolve_1_to_2a(p1)
        p2b = self.evolve_1_to_2b(p1)
        p2c = self.evolve_1_to_2c(p1)
        p2d = self.evolve_1_to_2d(p1)
        p3a = self.evolve_2a_to_3a(p2a)
        p3g = self.evolve_2a_to_3g(p2a)
        p3b = self.evolve_2b_to_3b(p2b)
        p3h = self.evolve_2b_to_3h(p2b)
        p3c = self.evolve_2c_to_3c(p2c)
        p3i = self.evolve_2c_to_3i(p2c)
        p3e = self.evolve_2d_to_3e(p2d)
        p3j = self.evolve_2d_to_3j(p2d)
        p4a = self.evolve_3a_to_4a(p3a)
        p4h = self.evolve_3g_to_4h(p3g)
        p4b = self.evolve_3b_to_4b(p3b)
        p4c = self.evolve_3c_to_4c(p3c)
        p4i = self.evolve_3i_to_4i(p3i)
        p4d = self.evolve_3e_to_4d(p3e)
        p4j = self.evolve_3j_to_4j(p3j)
        d3_2a, d3_2c = level_2a_to_3d(p2a), level_2c_to_3d(p2c)
        f3_2a, f3_2b = level_2a_to_3f(p2a), level_2b_to_3f(p2b)
        return {
            "1": p1,
            "2a": p2a,
            "3a": p3a,
            "3g": p3g,
            "4a": p4a,
            "4h": p4h,
            "2b": p2b,
            "3b": p3b,
            "3h": p3h,
            "4b": p4b,
            "2c": p2c,
            "3c": p3c,
            "3i": p3i,
            "4c": p4c,
            "4i": p4i,
            "2d": p2d,
            "3e": p3e,
            "3j": p3j,
            "4d": p4d,
            "4j": p4j,
            "3d_from_2a": d3_2a,
            "3d_from_2c": d3_2c,
            "4f_from_2a": self.evolve_3d_to_4f(d3_2a),
            "4f_from_2c": self.evolve_3d_to_4f(d3_2c),
            "3f_from_2a": f3_2a,
            "3f_from_2b": f3_2b,
            "4g_from_2a": self.evolve_3f_to_4g(f3_2a),
            "4g_from_2b": self.evolve_3f_to_4g(f3_2b),
            "4e_from_3d": d3_2c,
            "4e_from_3f": level_3f_to_4e(f3_2b),
        }

    def inflect_2a_from_1(self, p1: str, pos: str) -> dict[str, str]:
        """Compute regular Part 2a and 3a inflected forms from a Part 1 stem."""
        def join(stem: str, suffix: str) -> str:
            if suffix[0] in "aeiou":
                return stem + "q" + suffix
            return stem + suffix

        forms_1: dict[str, str] = {}
        if pos == "noun":
            forms_1 = {"ergative": join(p1, "pi"), "absolutive": join(p1, "on")}
        elif pos == "verb":
            forms_1 = {
                "present": join(p1, "e"),
                "past": join(p1, "qan"),
                "future": join(p1, "me"),
            }
        elif pos == "modifier":
            forms_1 = {
                "comparative": join(p1, "alan"),
                "superlative": join(p1, "kanqi"),
            }
        out: dict[str, str] = {}
        for k, f1 in forms_1.items():
            f2a = self.evolve_1_to_2a(f1)
            out[f"2a_{k}"] = f2a
            out[f"3a_{k}"] = self.evolve_2a_to_3a(f2a)
        return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evolve Part 1 roots across all onsa onsa onsa branches using live SCA² rules."
    )
    parser.add_argument("words", nargs="+", help="Part 1 root(s) to evolve")
    parser.add_argument(
        "--pos",
        choices=["noun", "verb", "modifier"],
        help="Also print regular Part 2a & 3a inflected forms",
    )
    args = parser.parse_args()

    sca = FamilySCA()
    for w in args.words:
        res = sca.evolve_all(w)
        print(f"Part 1: {res['1']}")
        print(f"  2a: {res['2a']:14s} -> 3a: {res['3a']:14s} -> 4a: {res['4a']:14s} |  3g: {res['3g']:14s} -> 4h: {res['4h']}")
        print(f"  2b: {res['2b']:14s} -> 3b: {res['3b']:14s} -> 4b: {res['4b']:14s} |  3h†: {res['3h']}")
        print(f"  2c: {res['2c']:14s} -> 3c: {res['3c']:14s} -> 4c: {res['4c']:14s} |  3i: {res['3i']:14s} -> 4i: {res['4i']}")
        print(f"  2d: {res['2d']:14s} -> 3e: {res['3e']:14s} -> 4d: {res['4d']:14s} |  3j: {res['3j']:14s} -> 4j: {res['4j']}")
        print(f"  3d (2a+2c): {res['3d_from_2a']} / {res['3d_from_2c']}  -> 4f: {res['4f_from_2a']} / {res['4f_from_2c']}")
        print(f"  3f (2a+2b): {res['3f_from_2a']} / {res['3f_from_2b']}  -> 4g: {res['4g_from_2a']} / {res['4g_from_2b']}")
        print(f"  4e (3d+3f): {res['4e_from_3d']} / {res['4e_from_3f']}")
        if args.pos:
            inf = sca.inflect_2a_from_1(w, args.pos)
            print("  Inflections:")
            for k, v in inf.items():
                print(f"    {k:16s}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
