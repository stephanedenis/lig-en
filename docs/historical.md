# The historical layer

`ss09` is a stylistic set, off by default. It rewrites a few letters that
limited typography replaced with digraphs.

| Historical | Unicode | Modern | Sound |
|---|---|---|---|
| þ thorn | U+00FE | `th` | /θ/, /ð/ |
| ȝ yogh | U+021D | `gh` | varied, often silent or /f/ |
| ƿ wynn | U+01BF | `w` | /w/ |
| ſ long s | U+017F | `s` (non-final) | /s/, /z/ |

## Rules

1. `t h` → þ (a ligature substitution).
2. `g h` → ȝ.
3. `w` → ƿ.
4. `s` → ſ when followed by a letter; a final `s` stays short.

The layer is compiled **before** `liga`, so it wins over the modern digraphs:
`think` → *þink* rather than a fused `th`; `ship` → *ſhip*; `night` → *niȝt*.
The long-s rule sees the base letters, not the already-fused ligature glyphs.

## What is not reconstructed

- **Eth ð** for voiced `th`: the layer uses thorn for both, as the brief asked.
- **Ash æ / ethel œ**: English learned spellings (`encyclopaedia`,
  `oesophagus`) are left as they are.
- **R rotunda, insular forms, st/ct ligatures**: not drawn.
- **Positional rules** beyond the final `s`: a historical long `s` was also
  avoided before `f` and in some abbreviation contexts; this layer keeps the
  simple non-final rule.
- **Case**: lowercase only; capitals are untouched.

## Known approximations

`ghost` becomes *ȝost* although its `gh` is not the historical sound; `w` is
rewritten even when silent (`write` → *ƿrite*). The layer is a display
convention, not a critical edition.
