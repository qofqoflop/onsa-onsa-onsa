# Binary Tally Numeral Notation

Although all **onsa onsa onsa** varieties use Latin-script orthographies for prose, their shared base-2 numeral heritage produced a compact, Cistercian-inspired **8-bit binary spine notation** used for ledgers (`puga`), wood/stone carvings (`kera` / `fuga`), noble house seals, and harbor crate tallies.

You can render any integer `0`–`65535` (or `-255`–`-1`) in this notation directly with:

```bash
python3 tools/numbers.py 7 48 100
```

---

## 1. Anatomy of an 8-Bit Spine Glyph

Each glyph encodes **one byte (`0`–`255`)** on a vertical spine (`│`) divided into four horizontal rungs, reading **bottom-to-top** on the right (low nibble, `1`–`8`) and **bottom-to-top** on the left (high nibble, `16`–`128`):

```text
  bit 7 (128) ══╬══ bit 3 (8)
  bit 6 (64)  ══╬══ bit 2 (4)
  bit 5 (32)  ══╬══ bit 1 (2)
  bit 4 (16)  ══╬══ bit 0 (1)
```

- **Right strokes** (`╠══`) mark `2⁰=1`, `2¹=2`, `2²=4`, `2³=8` from bottom to top.
- **Left strokes** (`══╣`) mark `2⁴=16`, `2⁵=32`, `2⁶=64`, `2⁷=128` from bottom to top.
- **Crossed rungs** (`══╬══`) mark both the left and right bits at that height.
- **Multi-byte numbers (`256`–`65535`)** place the high byte (`2⁸`–`2¹⁵`) immediately to the left of the low byte (`2⁰`–`2⁷`), mirroring spoken big-endian binary order.

### Special Signs

- **Zero (`iwinwa` / `ivnva` / `ivinva`):** an empty diamond on a grounded spine (`◇`), famously carved on the doorposts of ascetic houses that renounced the real-number rank ladder.
- **Negative (`neka` / `nega`):** a horizontal top cap (`──┬──`) crowning the spine.
- **Fractions:** numerator glyph stacked above denominator glyph separated by a single bar (mirroring `jonli`).
- **Prime-House Halo (`kenwi` / `kenü`):** in coastal `2c`/`3c` heraldry, prime-number house glyphs are encircled by a ring or eight-point star.

---

## 2. Reference Glyphs

```text
    0 (iwinwa)        1 (ejo)           2 (inun)          7 (unqiqe)
       │                 │                 │                 │
       ◇                 │                 │                ╠══
       │                 │                ╠══               ╠══
       ┴                ╠══                │                ╠══

   42 (ujokiqi)      48 (swe/ujose)   100 (qojoqu)      255 (all bits)
       │                 │                 │               ══╬══
       │                 │               ══╬══             ══╬══
     ══╬══             ══╣               ══╣               ══╬══
       │               ══╣                 │               ══╬══
```

*(Note how **48**, the iconic Part 2a/3a/3d `swe` crate bundle, forms a clean left-heavy half-step on the bottom two rungs—making it one of the fastest marks to chalk on harbor cargo!)*

---

## 3. Regional Epigraphic Styles (Stage 3)

| Branch | Medium | Stylistic Tradition |
| :--- | :--- | :--- |
| **Part 3a** *(Metropolitan)* | Reed pen & ink on archival ledgers (`puga`) | Crisp vertical spines with tiny subscript dots distinguishing **Class I** (oral-stem) vs. **Class II** (nasal-stem) registered house surnames. |
| **Part 3b** *(Highland)* | Chisel notches on cedar & slate (`kera`, `fuga`) | Angular V-notches cut directly into wooden tally-staves and clan boundary stones—favoring compact binary words over long analytic strings. |
| **Part 3c** *(Maritime)* | Wax seals & stamped brass on ship charters (`fuka`) | Circular compass-rose seals around the spine; prime-number aristocratic houses (**kenü**) add a top star above the spine. |
| **Part 3d** *(Harbor Creole)* | White chalk on wharves & shipping crates | Fast freehand spines; a diagonal slash through the `48` glyph (`swe`) counts whole crates, followed by loose remainder units. |
| **Part 3e** *(Oasis Federation)* | Engraved brass astrolabe rings & star-tablets | Radial spine glyphs paired with classifier dots (`ba`/`rà`/`ro`/`pe`/`ka`/`zo`), used to index prime constellations and desert caravan manifests. |
| **Part 3f** *(Valley-Pass Mixed)* | Split cedar tally-staves with inked wax seals | Hybrid market tallies: highland `2b` chisel-notches on the left half of the stave paired with lowland `2a` ink contract seals on the right. |
| **Part 4a–4e** *(Modern Era)* | Machine-readable QR-style house stamps & rail displays | Standardized 8-bit square grid glyphs derived from the vertical spine—used in `4a` digital IDs, `4b` Alpine dial-faces, `4c` shipping containers, `4d` rail-car codes, and `4e` inter-regional timetables. |
