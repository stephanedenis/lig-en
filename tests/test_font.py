"""Tests for Lig-EN, built and shaped with HarfBuzz."""

from __future__ import annotations

from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from ligen.build import DEMO_HEADER, build, demo_js
from ligen.table import LIGATURES

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def built(tmp_path_factory) -> dict[str, Path]:
    out = tmp_path_factory.mktemp("ligen")
    return build(out_dir=out, verbose=False)


@pytest.fixture(scope="session")
def font(built) -> TTFont:
    return TTFont(built["ttf"])


class Shaper:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.order = TTFont(path).getGlyphOrder()
        self.blob = hb.Blob.from_file_path(str(path))
        self.face = hb.Face(self.blob)
        self.font = hb.Font(self.face)

    def shape(self, text: str, liga: bool = True, features=None) -> list[str]:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"liga": liga} if features is None else features)
        return [self.order[info.codepoint] for info in buf.glyph_infos]

    def width(self, text: str, liga: bool = True) -> int:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"liga": liga})
        return sum(pos.x_advance for pos in buf.glyph_positions)


@pytest.fixture(scope="session")
def shaper(built) -> Shaper:
    return Shaper(built["ttf"])


@pytest.mark.parametrize("lig", LIGATURES, ids=[lig.grapheme for lig in LIGATURES])
def test_every_ligature_is_one_glyph(shaper: Shaper, lig) -> None:
    assert shaper.shape(lig.grapheme) == [lig.glyph]


@pytest.mark.parametrize("lig", LIGATURES, ids=[lig.grapheme for lig in LIGATURES])
def test_ligature_is_narrower(shaper: Shaper, lig) -> None:
    assert shaper.width(lig.grapheme) < shaper.width(lig.grapheme, liga=False)


@pytest.mark.parametrize(
    "word, expected",
    [
        ("catch", ["c", "a", "tch.liga"]),
        ("church", ["ch.liga", "u", "r", "ch.liga"]),
        ("night", ["n", "igh.liga", "t"]),
        ("nation", ["n", "a", "tion.liga"]),
        ("vision", ["v", "i", "sion.liga"]),
        ("nature", ["n", "a", "ture.liga"]),
        ("queen", ["qu.liga", "ee.liga", "n"]),
    ],
)
def test_longest_match(shaper: Shaper, word: str, expected: list[str]) -> None:
    assert shaper.shape(word) == expected


def test_historical_thorn(shaper: Shaper) -> None:
    assert shaper.shape("think", features={"ss09": True}) == ["thorn", "i", "n", "k"]
    assert shaper.shape("the", features={"ss09": True}) == ["thorn", "e"]


def test_historical_yogh(shaper: Shaper) -> None:
    assert shaper.shape("night", features={"ss09": True}) == [
        "n",
        "i",
        "uni021D",
        "t",
    ]


def test_historical_wynn(shaper: Shaper) -> None:
    assert shaper.shape("water", features={"ss09": True}) == [
        "uni01BF",
        "a",
        "t",
        "e",
        "r",
    ]


def test_historical_long_s(shaper: Shaper) -> None:
    assert shaper.shape("see", features={"ss09": True}) == ["longs", "ee.liga"]
    assert shaper.shape("sons", features={"ss09": True}) == ["longs", "o", "n", "s"]
    assert shaper.shape("is", features={"ss09": True}) == ["i", "s"]
    assert shaper.shape("ship", features={"ss09": True}) == ["longs", "h", "i", "p"]


def test_historical_is_off_by_default(shaper: Shaper) -> None:
    assert shaper.shape("think") == ["th.liga", "i", "n", "k"]
    assert shaper.shape("water") == ["w", "a", "t", "e", "r"]


def test_transformed_glyphs_exist(font: TTFont) -> None:
    order = set(font.getGlyphOrder())
    for name in ("thorn", "uni021D", "uni01BF", "longs"):
        assert name in order


def test_family_names(font: TTFont) -> None:
    assert font["name"].getDebugName(1) == "Lig-EN"
    assert font["name"].getDebugName(2) == "Regular"
    assert font["name"].getDebugName(6) == "LigEN-Regular"


def test_version(font: TTFont) -> None:
    assert font["head"].fontRevision == pytest.approx(0.1, abs=0.001)


def test_features_exist(font: TTFont) -> None:
    tags = {record.FeatureTag for record in font["GSUB"].table.FeatureList.FeatureRecord}
    assert {"liga", "ss09"} <= tags


def test_ligature_glyphs_are_simple(font: TTFont) -> None:
    for lig in LIGATURES:
        glyph = font["glyf"][lig.glyph]
        assert glyph.numberOfContours > 0
        assert not getattr(glyph, "components", [])


def test_ligature_glyphs_are_not_encoded(font: TTFont) -> None:
    encoded = set(font.getBestCmap().values())
    for lig in LIGATURES:
        assert lig.glyph not in encoded


def test_woff2_is_valid(built) -> None:
    woff2 = TTFont(built["woff2"])
    assert woff2.flavor == "woff2"
    assert len(woff2.getGlyphOrder()) == len(TTFont(built["ttf"]).getGlyphOrder())


def test_subset_keeps_latin(font: TTFont) -> None:
    cmap = font.getBestCmap()
    for char in "aàâäéèêëîïôöùûüÿçœæ«»’…€":
        assert ord(char) in cmap, char


def test_demo_data_is_generated_from_table() -> None:
    current = (ROOT / "demo" / "ligatures.js").read_text(encoding="utf-8")
    assert current == DEMO_HEADER + demo_js()
