"""The English grapheme table.

One symbol, one sound: a multi-letter spelling that notes a single sound is
fused into one glyph by ``liga``. The historical layer (``ss09``) replaces the
letters that limited typography erased: thorn for ``th``, yogh for ``gh``,
wynn for ``w``, long s for a non-final ``s``.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Ligature:
    grapheme: str
    sequence: tuple[str, ...]
    sound: str
    example: str
    note: str = ""

    @property
    def glyph(self) -> str:
        return f"{self.grapheme}.liga"


#: Ordered by spelling, not by sound. The compiler sorts by sequence length.
LIGATURES: tuple[Ligature, ...] = (
    # consonants
    Ligature("th", ("t", "h"), "θ / ð", "think"),
    Ligature("sh", ("s", "h"), "ʃ", "ship"),
    Ligature("ch", ("c", "h"), "tʃ", "church"),
    Ligature("ph", ("p", "h"), "f", "phone"),
    Ligature("wh", ("w", "h"), "w", "when"),
    Ligature("ck", ("c", "k"), "k", "back"),
    Ligature("ng", ("n", "g"), "ŋ", "sing"),
    Ligature("qu", ("q", "u"), "kw", "queen"),
    # vowels
    Ligature("ea", ("e", "a"), "iː", "read"),
    Ligature("ee", ("e", "e"), "iː", "see"),
    Ligature("oo", ("o", "o"), "uː", "moon"),
    Ligature("ou", ("o", "u"), "aʊ", "out"),
    Ligature("ow", ("o", "w"), "aʊ", "cow"),
    Ligature("oi", ("o", "i"), "ɔɪ", "coin"),
    Ligature("oy", ("o", "y"), "ɔɪ", "boy"),
    Ligature("ai", ("a", "i"), "eɪ", "rain"),
    Ligature("ay", ("a", "y"), "eɪ", "day"),
    Ligature("oa", ("o", "a"), "oʊ", "boat"),
    Ligature("au", ("a", "u"), "ɔː", "autumn"),
    Ligature("aw", ("a", "w"), "ɔː", "saw"),
    Ligature("ew", ("e", "w"), "juː", "new"),
    Ligature("ie", ("i", "e"), "iː", "field"),
    # trigraphs and suffixes
    Ligature("igh", ("i", "g", "h"), "aɪ", "night"),
    Ligature("tch", ("t", "c", "h"), "tʃ", "catch"),
    Ligature("dge", ("d", "g", "e"), "dʒ", "bridge"),
    Ligature("tion", ("t", "i", "o", "n"), "ʃən", "nation"),
    Ligature("sion", ("s", "i", "o", "n"), "ʒən", "vision"),
    Ligature("ture", ("t", "u", "r", "e"), "tʃər", "nature"),
)


def sorted_for_feature() -> list[Ligature]:
    """Longest sequences first: ``tch`` before ``ch``, ``tion`` before ``ion``."""
    return sorted(LIGATURES, key=lambda lig: (-len(lig.sequence), lig.grapheme))
