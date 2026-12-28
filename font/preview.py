"""HarfBuzz로 텍스트를 조판해 PNG로 렌더링.

    .venv/bin/python font/preview.py out.png "첫 줄" "둘째 줄" ...
    옵션:  --features -calt     (기능 켜기/끄기)
           --font serif              (sans | serif | serifedit | hook | hand | script | cursive | bangul | myeongjo | .otf 경로)
"""
import argparse
import subprocess
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

BUILD = Path(__file__).resolve().parent.parent / "build"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("lines", nargs="+")
    ap.add_argument("--features", default="")
    ap.add_argument("--font", default="sans")
    ap.add_argument("--size", type=float, default=0.05, help="scale (px per font unit)")
    a = ap.parse_args()

    feats = {}
    for f in filter(None, a.features.split(",")):
        feats[f.lstrip("-")] = not f.startswith("-")

    FONT = {"sans": BUILD / "PurasugiProto.otf", "serif": BUILD / "PurasugiSerifProto.otf",
            "serifedit": BUILD / "PurasugiSerifEditProto.otf",
            "hook": BUILD / "PurasugiHookProto.otf", "hand": BUILD / "PurasugiHandProto.otf",
            "script": BUILD / "PurasugiScriptProto.otf", "cursive": BUILD / "PurasugiCursiveProto.otf",
            "bangul": BUILD / "PurasugiBangulProto.otf",
            "myeongjo": BUILD / "PurasugiBangulMyeongjoProto.otf"}.get(a.font, Path(a.font))
    blob = hb.Blob.from_file_path(str(FONT))
    hbfont = hb.Font(hb.Face(blob))
    tt = TTFont(FONT)
    gs, order = tt.getGlyphSet(), tt.getGlyphOrder()

    s, line_h, pad = a.size, 1300, 400
    paths, max_w = [], 0
    for i, text in enumerate(a.lines):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hbfont, buf, feats)
        x, y = pad, pad + 950 + i * line_h
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen = SVGPathPen(gs)
            gs[order[info.codepoint]].draw(pen)
            d = pen.getCommands()
            if d:
                paths.append(f'<path transform="translate({x + pos.x_offset},{y}) scale(1,-1)" d="{d}"/>')
            x += pos.x_advance
        max_w = max(max_w, x)

    W, H = (max_w + pad) * s, (pad * 2 + line_h * len(a.lines)) * s
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}">'
           f'<rect width="100%" height="100%" fill="white"/>'
           f'<g transform="scale({s})" fill="black">{"".join(paths)}</g></svg>')
    svg_path = Path(a.out).with_suffix(".svg")
    svg_path.write_text(svg)
    subprocess.run(["rsvg-convert", "-o", a.out, str(svg_path)], check=True)
    svg_path.unlink()


if __name__ == "__main__":
    main()
