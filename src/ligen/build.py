"""Build Lig-EN from Inter.

1. instantiate Inter at ``wght=400`` / ``opsz=14`` and rename it ``Lig-EN``;
2. fuse each English spelling with a boolean union (skia-pathops);
3. compile ``liga`` (modern) and ``ss09`` (historical: þ, ȝ, ƿ, ſ);
4. subset to Latin, punctuation and the historical glyphs;
5. write ``dist/LigEN-Regular.ttf`` and ``.woff2``.
"""

from __future__ import annotations

import argparse
import copy
import json
from datetime import datetime, timezone
from pathlib import Path

import pathops

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables.otTables import FeatureRecord
from fontTools.varLib.instancer import instantiateVariableFont

from .geometry import Geometry, overlap_offsets, union_glyph
from .table import LIGATURES, sorted_for_feature

ROOT = Path(__file__).resolve().parents[2]
BASE_FONT = ROOT / "assets" / "Inter-var.ttf"
DIST = ROOT / "dist"

FAMILY = "Lig-EN"
STYLE = "Regular"
VERSION = "0.200"
PS_NAME = "LigEN-Regular"

#: Feature tag of the historical layer (Inter already uses ss01–ss08).
HISTORICAL_TAG = "ss09"

LETTERS = "a b c d e f g h i j k l m n o p q r s t u v w x y z"

UNICODE_RANGES = (
    (0x0020, 0x024F),  # Latin, Latin-1, Latin Extended-A/B
    (0x0300, 0x036F),  # combining marks
    (0x2000, 0x206F),  # punctuation
    (0x20AC, 0x20AC),  # euro
)

LAYOUT_FEATURES = [
    "ccmp",
    "locl",
    "liga",
    "calt",
    "dlig",
    "kern",
    "mark",
    "mkmk",
    "rlig",
    HISTORICAL_TAG,
]


def _display(path: Path) -> Path | str:
    try:
        return path.relative_to(ROOT)
    except ValueError:
        return path


def _fixed_timestamp() -> int:
    unix = datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()
    return int(unix) + 2_082_844_800


def _unicodes() -> list[int]:
    codes: list[int] = []
    for start, end in UNICODE_RANGES:
        codes.extend(range(start, end + 1))
    return codes


def _instantiate(base: Path) -> TTFont:
    font = TTFont(base)
    if "fvar" not in font:
        raise ValueError(f"{base} is not a variable font")
    instantiateVariableFont(
        font, {"wght": 400, "opsz": 14}, inplace=True, updateFontNames=False
    )
    return font


def rename(font: TTFont) -> None:
    name = font["name"]
    drop = {1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 16, 17, 18, 20, 21, 22, 25}
    for record in list(name.names):
        if record.nameID in drop:
            name.names.remove(record)

    copyright_notice = (
        "Copyright 2026 Stéphane Denis. "
        "Derived from Inter, Copyright 2016 The Inter Project Authors "
        "(https://github.com/rsms/inter), under the SIL Open Font License 1.1."
    )
    records = {
        0: copyright_notice,
        1: FAMILY,
        2: STYLE,
        3: f"{VERSION};LIGF;{PS_NAME}",
        4: f"{FAMILY} {STYLE}",
        5: f"Version {VERSION}",
        6: PS_NAME,
        13: (
            "This Font Software is licensed under the SIL Open Font License, "
            "Version 1.1. This license is available with a FAQ at "
            "https://openfontlicense.org"
        ),
        14: "https://openfontlicense.org",
        16: FAMILY,
        17: STYLE,
    }
    for name_id, value in records.items():
        name.setName(value, name_id, 3, 1, 0x409)
        name.setName(value, name_id, 1, 0, 0)

    font["head"].fontRevision = float(VERSION)
    font["OS/2"].achVendID = "LIGF"


#: Letters whose aperture stays open in a fused ligature.
APERTURE_FIRST = frozenset({"c", "e"})
APERTURE_GAP = 60
APERTURE_BRIDGE_Y = 90
APERTURE_BRIDGE_THICKNESS = 90


def _nearest_y(profile: dict[int, tuple[float, float]], target: int) -> int:
    return min(profile, key=lambda y: abs(y - target))


def _capsule_path(x0: float, x1: float, y: float, thickness: float):
    import math

    radius = thickness / 2
    points = []
    for index in range(13):
        angle = -math.pi / 2 + index * math.pi / 12
        points.append((x1 + radius * math.cos(angle), y + radius * math.sin(angle)))
    for index in range(13):
        angle = math.pi / 2 + index * math.pi / 12
        points.append((x0 + radius * math.cos(angle), y + radius * math.sin(angle)))
    path = pathops.Path()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.close()
    return path


def _aperture_glyph(glyph_set, glyf, sequence, geometries, x_height, hmtx):
    """Fuse the first pair with an open aperture and a foot bridge."""
    first = geometries[sequence[0]]
    second = geometries[sequence[1]]
    y_top = _nearest_y(first.profile, int(0.82 * x_height))
    second_left = second.profile[_nearest_y(second.profile, y_top)][0]
    offsets = [0, round(first.profile[y_top][1] + APERTURE_GAP - second_left)]
    for index in range(2, len(sequence)):
        offsets.append(
            offsets[-1]
            + glyf[sequence[index - 1]].xMax
            - glyf[sequence[index]].xMin
            - 120
        )

    y_bridge = _nearest_y(first.profile, APERTURE_BRIDGE_Y)
    y_bridge_second = _nearest_y(second.profile, y_bridge)
    left = first.profile[y_bridge][1] - 10
    right = second.profile[y_bridge_second][0] + offsets[1] + 10
    x0, x1 = min(left, right), max(left, right)
    bridge = _capsule_path(x0, x1, y_bridge, APERTURE_BRIDGE_THICKNESS)

    paths = []
    for name, dx in zip(sequence, offsets):
        path = pathops.Path()
        glyph_set[name].draw(path.getPen(glyphSet=glyph_set))
        if dx:
            path = path.transform(1, 0, 0, 1, dx, 0)
        paths.append(path)
    paths.append(bridge)

    merged = paths[0]
    for path in paths[1:]:
        merged = pathops.op(merged, path, pathops.PathOp.UNION)
    pen = TTGlyphPen(None)
    merged.draw(pen)
    glyph = pen.glyph()
    glyph.recalcBounds(glyf)
    return glyph, offsets[-1] + hmtx[sequence[-1]][0]


def add_ligature_glyphs(font: TTFont) -> None:
    """Fuse the letters of each spelling into a single clean contour."""
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()
    x_height = font["OS/2"].sxHeight
    geometries: dict[str, Geometry] = {}

    def geometry(name: str) -> Geometry:
        if name not in geometries:
            if name not in glyf:
                raise KeyError(f"missing base glyph: {name}")
            geometries[name] = Geometry(glyph_set, name, x_height)
        return geometries[name]

    for lig in LIGATURES:
        for base in lig.sequence:
            geometry(base)
        if lig.sequence[0] in APERTURE_FIRST:
            glyph, advance = _aperture_glyph(
                glyph_set, glyf, lig.sequence, geometries, x_height, hmtx
            )
        else:
            offsets = overlap_offsets(glyf, lig.sequence, 120)
            glyph = union_glyph(glyph_set, lig.sequence, offsets, glyf)
            advance = offsets[-1] + hmtx[lig.sequence[-1]][0]
        glyf[lig.glyph] = glyph
        hmtx[lig.glyph] = (advance, glyph.xMin)


def feature_text() -> str:
    rules = "\n".join(
        f"  sub {' '.join(lig.sequence)} by {lig.glyph};"
        for lig in sorted_for_feature()
    )
    return f"""\
languagesystem DFLT dflt;
languagesystem latn dflt;

# Historical layer: the letters that limited typography erased.
# Thorn replaces th, yogh replaces gh, wynn replaces w, and a non-final s
# becomes a long s. It runs before the modern ligatures so that th/sh/wh do
# not consume the letters first.
lookup HISTORICAL_LIGATURES {{
  sub t h by thorn;
  sub g h by uni021D;
}} HISTORICAL_LIGATURES;

lookup HISTORICAL_W {{
  sub w by uni01BF;
}} HISTORICAL_W;

lookup HISTORICAL_S {{
  sub s' [{LETTERS}] by longs;
}} HISTORICAL_S;

feature {HISTORICAL_TAG} {{
  lookup HISTORICAL_LIGATURES;
  lookup HISTORICAL_W;
  lookup HISTORICAL_S;
}} {HISTORICAL_TAG};

lookup LIGATURES {{
{rules}
}} LIGATURES;

feature liga {{
  lookup LIGATURES;
}} liga;
"""


def _prepare_font(base_font: Path) -> TTFont:
    font = _instantiate(base_font)
    rename(font)
    add_ligature_glyphs(font)
    font.setGlyphOrder(list(font.getGlyphOrder()))
    return font


def _remap_lookup_records(obj, base: int, seen: set[int] | None = None) -> None:
    if seen is None:
        seen = set()
    if id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj, otTables.SubstLookupRecord):
        obj.LookupListIndex += base
        return
    if isinstance(obj, (list, tuple)):
        for item in obj:
            _remap_lookup_records(item, base, seen)
        return
    if hasattr(obj, "__dict__"):
        for value in obj.__dict__.values():
            _remap_lookup_records(value, base, seen)


def merge_features(destination: TTFont, source: TTFont, tags: tuple[str, ...]) -> None:
    """Merge compiled features into Inter's GSUB, keeping GPOS/GDEF."""
    dst = destination["GSUB"].table
    src = source["GSUB"].table

    records = [r for r in src.FeatureList.FeatureRecord if r.FeatureTag in tags]
    found = {record.FeatureTag for record in records}
    if found != set(tags):
        raise RuntimeError(f"features not compiled: {set(tags) - found}")

    first_lookup = len(dst.LookupList.Lookup)
    for lookup in src.LookupList.Lookup:
        dst.LookupList.Lookup.append(lookup)
    dst.LookupList.LookupCount = len(dst.LookupList.Lookup)
    for lookup in dst.LookupList.Lookup[first_lookup:]:
        _remap_lookup_records(lookup, first_lookup)

    existing = {record.FeatureTag: record for record in dst.FeatureList.FeatureRecord}
    feature_indices = []
    for record in records:
        indices = [first_lookup + index for index in record.Feature.LookupListIndex]
        if record.FeatureTag in existing:
            existing[record.FeatureTag].Feature.LookupListIndex.extend(indices)
            continue
        feature = FeatureRecord()
        feature.FeatureTag = record.FeatureTag
        feature.Feature = copy.deepcopy(record.Feature)
        feature.Feature.LookupListIndex = indices
        feature_indices.append(len(dst.FeatureList.FeatureRecord))
        dst.FeatureList.FeatureRecord.append(feature)
    dst.FeatureList.FeatureCount = len(dst.FeatureList.FeatureRecord)

    for script_record in dst.ScriptList.ScriptRecord:
        if script_record.ScriptTag not in {"DFLT", "latn"}:
            continue
        script = script_record.Script
        lang_systems = []
        if script.DefaultLangSys is not None:
            lang_systems.append(script.DefaultLangSys)
        lang_systems.extend(lang.LangSys for lang in script.LangSysRecord)
        for lang_sys in lang_systems:
            for feature_index in feature_indices:
                if feature_index not in lang_sys.FeatureIndex:
                    lang_sys.FeatureIndex.append(feature_index)
            lang_sys.FeatureIndex.sort()
            lang_sys.FeatureCount = len(lang_sys.FeatureIndex)


def subset(font: TTFont) -> None:
    options = Options()
    options.layout_features = LAYOUT_FEATURES
    options.name_IDs = ["*"]
    options.name_legacy = True
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.recalc_bounds = True
    options.glyph_names = True
    options.drop_tables = ["DSIG"]
    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes=_unicodes())
    subsetter.subset(font)


def build(
    base_font: Path = BASE_FONT,
    out_dir: Path = DIST,
    do_subset: bool = True,
    verbose: bool = True,
) -> dict[str, Path]:
    font = _prepare_font(base_font)
    twin = _prepare_font(base_font)
    addOpenTypeFeaturesFromString(twin, feature_text())
    merge_features(font, twin, (HISTORICAL_TAG, "liga"))

    if do_subset:
        subset(font)

    out_dir.mkdir(parents=True, exist_ok=True)
    ttf_path = out_dir / f"{PS_NAME}.ttf"
    font["head"].modified = _fixed_timestamp()
    font.recalcTimestamp = False
    font.save(ttf_path)

    woff2_font = TTFont(ttf_path, recalcTimestamp=False)
    woff2_font.flavor = "woff2"
    woff2_path = out_dir / f"{PS_NAME}.woff2"
    woff2_font.recalcTimestamp = False
    woff2_font.save(woff2_path)

    if verbose:
        print(f"{_display(ttf_path)}  ({ttf_path.stat().st_size / 1024:.0f} Kio)")
        print(f"{_display(woff2_path)} ({woff2_path.stat().st_size / 1024:.0f} Kio)")
        print(f"{len(font.getGlyphOrder())} glyphs, {len(LIGATURES)} ligatures")
    return {"ttf": ttf_path, "woff2": woff2_path}


def demo_js() -> str:
    rows = [
        {
            "grapheme": lig.grapheme,
            "sound": lig.sound,
            "example": lig.example,
            "note": lig.note,
        }
        for lig in LIGATURES
    ]
    return "window.LIGATURES = " + json.dumps(rows, ensure_ascii=False, indent=2) + ";\n"


DEMO_HEADER = "// Generated by tools/build.py from src/ligen/table.py — do not edit.\n"


def export_demo(path: Path = ROOT / "demo" / "ligatures.js") -> Path:
    path.write_text(DEMO_HEADER + demo_js(), encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Lig-EN.")
    parser.add_argument("--base", type=Path, default=BASE_FONT)
    parser.add_argument("--out", type=Path, default=DIST)
    parser.add_argument("--no-subset", action="store_true")
    args = parser.parse_args()
    build(args.base, args.out, do_subset=not args.no_subset)
    print(_display(export_demo()))


if __name__ == "__main__":
    main()
