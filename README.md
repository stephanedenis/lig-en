# Lig-EN

**One symbol, one sound.**

[![build](https://github.com/stephanedenis/lig-en/actions/workflows/build.yml/badge.svg)](https://github.com/stephanedenis/lig-en/actions/workflows/build.yml)
[![demo](https://img.shields.io/badge/demo-online-1f4d6b)](https://stephanedenis.github.io/lig-en/)
[![font](https://img.shields.io/badge/font-SIL%20OFL%201.1-blue)](OFL.txt)
[![code](https://img.shields.io/badge/code-MIT-green)](LICENSE)

Lig-EN is an **English web font of sound ligatures**. Twenty-eight spellings
that note a single sound — `th`, `sh`, `ea`, `igh`, `tion`… — are fused into one
glyph by the OpenType `liga` feature.

The font also carries a **historical layer** (`ss09`): it brings back the
letters that limited typography erased — thorn **þ** for `th`, yogh **ȝ** for
`gh`, wynn **ƿ** for `w`, and the long s **ſ** for a non-final `s`.

> **Demo:** <https://stephanedenis.github.io/lig-en/>
> **Browser tests:** <https://stephanedenis.github.io/lig-en/test.html>
> **Family:** <https://stephanedenis.github.io/fonofonts/> — the three Lig
> fonts (fr, en, zh) in one place.

This is the English sibling of [Lig-FR](https://github.com/stephanedenis/lig-fr).

> **A matter of taste.** Some will call this **heresy**: touching the letters,
> fusing what spelling separates, replacing sequences with symbols. Others will
> find it **practical**: one sound, one sign, less ambiguity on the page.
>
> Take the time to see what this **free and open** font can bring. If you do not
> like it, feel free to propose variants with your own improvements: the project
> is open, the files are there, and disagreement often makes the best ideas.

## The twenty-eight ligatures

| Spelling | Sound | Example | |
|---|---|---|---|
| `th` | /θ/, /ð/ | think | |
| `sh` | /ʃ/ | ship | |
| `ch` | /tʃ/ | church | |
| `ph` | /f/ | phone | |
| `wh` | /w/ | when | |
| `ck` | /k/ | back | |
| `ng` | /ŋ/ | sing | |
| `qu` | /kw/ | queen | |
| `ea` | /iː/ | read | many exceptions |
| `ee` | /iː/ | see | |
| `oo` | /uː/ | moon | |
| `ou` | /aʊ/ | out | |
| `ow` | /aʊ/ | cow | |
| `oi` | /ɔɪ/ | coin | |
| `oy` | /ɔɪ/ | boy | |
| `ai` | /eɪ/ | rain | |
| `ay` | /eɪ/ | day | |
| `oa` | /oʊ/ | boat | |
| `au` | /ɔː/ | autumn | |
| `aw` | /ɔː/ | saw | |
| `ew` | /juː/ | new | |
| `ie` | /iː/ | field | |
| `igh` | /aɪ/ | night | |
| `tch` | /tʃ/ | catch | |
| `dge` | /dʒ/ | bridge | |
| `tion` | /ʃən/ | nation | |
| `sion` | /ʒən/ | vision | |
| `ture` | /tʃər/ | nature | |

English spelling is famously irregular. The table is a **sound-first
approximation**: `ea` in *read* and *bread*, `ou` in *out* and *you*, or `ough`
are not one sound, and the font does not pretend to decide them. The ligature
is orthographic — it groups the letters, it does not transcribe the phoneme.

## Historical layer

`font-feature-settings: "ss09" 1` (or the **Historical** toggle in the demo)
rewrites:

| Modern | Historical | Rule |
|---|---|---|
| `th` | **þ** | thorn, the old /θ/ and /ð/ letter |
| `gh` | **ȝ** | yogh, the old `gh` letter |
| `w` | **ƿ** | wynn, the old /w/ letter |
| `s` (non-final) | **ſ** | long s |

The layer runs **before** `liga`: `think` becomes *þink* instead of a fused
`th`; `ship` becomes *ſhip*; `night` becomes *niȝt*. The final `s` stays short
(`sons` → *ſons*). It is lowercase-only and deliberately a stylistic set: the
underlying text is never changed.

Known approximations: `ghost` becomes *ȝost* (the `gh` is not the historical
sound here); `w` is rewritten even where it is silent (`write` → *ƿrite*);
learned `ae`/`oe` ligatures are not reconstructed.

## Use it

```css
@font-face {
  font-family: "Lig-EN";
  src: url("dist/LigEN-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
}

.modern {
  font-family: "Lig-EN", system-ui, sans-serif;
  font-feature-settings: "liga" 1;
}

.historical {
  font-family: "Lig-EN", system-ui, sans-serif;
  font-feature-settings: "liga" 1, "ss09" 1;
}

/* Turn the ligatures off */
.plain {
  font-feature-settings: "liga" 0;
}
```

The files are in [`dist/`](dist/): `LigEN-Regular.woff2` (42 Kio) and
`LigEN-Regular.ttf` (116 Kio). The font is subsetted to Latin, punctuation and
the historical glyphs.

### Bilingual

The two projects are separate families. For mixed text, switch the family with
the language:

```css
:lang(fr) { font-family: "Lig-FR", system-ui, sans-serif; }
:lang(en) { font-family: "Lig-EN", system-ui, sans-serif; }
```

The document or fragment language (`<html lang="fr">`, `<span lang="en">`)
selects the rule; `font-family` then decides which ligature table is used. Each
family knows only its own: `lang` alone does not switch the ligatures.

## Build and test

Python ≥ 3.10. No network access is needed: Inter is in `assets/`.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/python tools/build.py   # writes dist/ and demo/ligatures.js
.venv/bin/python -m pytest        # builds then checks shaping
```

or `make check`. The build is reproducible: a clean clone rebuilds the same
files (same SHA-256).

## How it works

1. **Base.** [Inter](https://github.com/rsms/inter) is instantiated at
   `wght=400` / `opsz=14`, then renamed `Lig-EN` (the font remains SIL OFL 1.1).
2. **Fusion.** Each ligature is a simple glyph whose letter contours are merged
   by a boolean union (skia-pathops); a 120-unit overlap fuses the letters.
3. **`liga`.** Twenty-eight rules, longest match first (`tch` before `ch`,
   `tion` before `ion`).
4. **`ss09`.** The historical layer: `th` → þ, `gh` → ȝ, `w` → ƿ, non-final
   `s` → ſ. It is compiled before `liga` so the modern digraphs do not consume
   the letters first.
5. **Subset.** Latin, punctuation and the historical glyphs; 984 glyphs,
   42 Kio WOFF2.

## Limits

- **Orthographic, not phonetic.** English `ea`, `ou`, `ow`, `ough` are not one
  sound; the table is a reading aid, not a pronunciation dictionary.
- **Lowercase only.** `THINK` stays `THINK`.
- **Context is shallow.** `gh` is rewritten everywhere, including *ghost*;
  `w` even when silent.
- **Not a text face for long reading.** It is a display and learning face;
  switch `liga` off for plain text.

## License and credits

- **The font** (`dist/*.ttf`, `dist/*.woff2`) is derived from Inter and remains
  under the [SIL Open Font License 1.1](OFL.txt). Copyright 2016 The Inter
  Project Authors; modifications Copyright 2026 Stéphane Denis.
- **The code** (scripts, demo, tests) is under the [MIT license](LICENSE).
- **Inter**: <https://github.com/rsms/inter>, by Rasmus Andersson.
