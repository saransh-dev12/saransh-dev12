#!/usr/bin/env python3
"""Draws the profile graphics in assets/v8, in the portfolio's "ON AIR" look.

Text is turned into outlines, so the fonts render the same everywhere: GitHub
shows SVGs as images, which cannot load web fonts.

    uv run --with fonttools --with brotli scripts/build-skin.py FONT_DIR

FONT_DIR holds the Latin woff2 files of Anybody, Instrument Sans and Martian
Mono (a built copy of the portfolio has them in .next/static/media). Icons are
in scripts/icons.json. activity.svg is drawn by build-activity.mjs.
"""

import json
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/v8"
INK, PANEL, PAPER, DIM = "#0b0a14", "#15131f", "#f4f5ff", "#a9a8bd"
GREEN, LIME, CYAN, LILAC, PINK, YELLOW, BLUE = CH = [
    "#2be38b", "#d9ff3f", "#35d6ff", "#c4a3ff", "#ff7db8", "#ffd51f", "#5e93ff"]
SITE = "saransh-pandey.vercel.app"

# ---- type ---------------------------------------------------------------------

FONTS = {}


def find_fonts(folder):
    for path in sorted(Path(folder).glob("*.woff2")):
        font = TTFont(path)
        family = font["name"].getDebugName(1)
        cmap = font.getBestCmap()
        for key in ("Anybody", "Instrument Sans", "Martian Mono"):
            if family.startswith(key) and ord("A") in cmap and ord("a") in cmap:
                FONTS.setdefault(key, path)
    missing = {"Anybody", "Instrument Sans", "Martian Mono"} - set(FONTS)
    if missing:
        sys.exit(f"Fonts not found in {folder}: {', '.join(sorted(missing))}")


CACHE = {}


def face(family, **axes):
    key = (family, tuple(sorted(axes.items())))
    if key not in CACHE:
        font = TTFont(FONTS[family])
        limits = {a.axisTag: axes.get(a.axisTag, a.defaultValue) for a in font["fvar"].axes}
        CACHE[key] = instantiateVariableFont(font, limits)
    return CACHE[key]


def disp(wght=900, wdth=125):
    return face("Anybody", wght=wght, wdth=wdth)


def body(wght=500):
    return face("Instrument Sans", wght=wght)


def mono(wght=500):
    return face("Martian Mono", wght=wght)


def shape(font, text, size, track=0.0):
    """Path data for `text` with its baseline at 0,0, and the advance width."""
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    scale = size / font["head"].unitsPerEm
    x, parts = 0.0, []
    for char in text:
        name = cmap.get(ord(char))
        if name is None:
            sys.exit(f"No glyph for {char!r}")
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        d = pen.getCommands()
        if d:
            parts.append(f'<path transform="translate({x:.1f} 0) scale({scale:.5f} {-scale:.5f})" d="{d}"/>')
        x += glyphs[name].width * scale + track
    return "".join(parts), x - track


def text(font, string, x, y, size, fill, anchor="start", track=0.0, fit=None, extra=""):
    inner, width = shape(font, string, size, track)
    sx = 1.0
    if fit and width > fit[1]:
        sx = fit[1] / width
    elif fit and fit[0]:
        sx = fit[0] / width
    shift = {"start": 0, "middle": width * sx / 2, "end": width * sx}[anchor]
    squeeze = "" if sx == 1.0 else f" scale({sx:.4f} 1)"
    return f'<g fill="{fill}" transform="translate({x - shift:.1f} {y}){squeeze}" {extra}>{inner}</g>'


def width_of(font, string, size, track=0.0):
    return shape(font, string, size, track)[1]


# ---- pieces -------------------------------------------------------------------


def svg(name, w, h, label, content):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{label}">\n{content}\n</svg>\n')


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def bars(x, y, w, h, gap=0, live=True):
    """The seven channels, as a strip whose bars rise and fall."""
    each = (w - gap * 6) / 7
    out = []
    for i, colour in enumerate(CH):
        bx = x + i * (each + gap)
        low, high = h * (0.45 + 0.08 * (i % 3)), h
        anim = ""
        if live:
            dur = 2.6 + (i * 0.37) % 1.4
            anim = (f'<animate attributeName="height" values="{high};{low:.0f};{high}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{y};{y + high - low:.0f};{y}" dur="{dur:.2f}s" repeatCount="indefinite"/>')
        out.append(f'<rect x="{bx:.1f}" y="{y}" width="{each + 0.5:.1f}" height="{h}" fill="{colour}">{anim}</rect>')
    return "".join(out)


def tally(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="13" fill="#ff4b4b"><animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/></circle>')


def header():
    c = rect(0, 0, 1200, 600, INK, 24)
    c += tally(60, 63) + text(mono(700), "ON AIR", 88, 74, 30, PAPER, track=2)
    c += text(mono(500), "GURGAON  ·  2027", 1160, 74, 26, DIM, anchor="end")
    c += text(disp(900, 150), "SARANSH", 40, 260, 214, PAPER, fit=(1120, 1120))
    c += text(disp(900, 150), "PANDEY", 40, 448, 214, PAPER, fit=(1120, 1120))
    lines = [(GREEN, "APIs that are safe to retry"), (LIME, "Workflows that survive a crash"),
             (CYAN, "Answers that show their sources")]
    for i, (colour, line) in enumerate(lines):
        values = ";".join("1" if k == i else "0" for k in range(3)) + (";1" if i == 0 else ";0")
        c += (f'<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="{values}" keyTimes="0;0.333;0.666;1" '
              f'calcMode="discrete" dur="9s" repeatCount="indefinite"/>'
              + rect(42, 486, 22, 34, colour) + text(body(600), line, 82, 516, 40, colour) + "</g>")
    c += bars(40, 542, 1120, 34, gap=8)
    svg("header.svg", 1200, 600,
        "Saransh Pandey, software engineer. APIs that are safe to retry, workflows that survive a crash, answers that show their sources.", c)


def buttons():
    for name, label, colour in (("portfolio", "PORTFOLIO", GREEN), ("linkedin", "LINKEDIN", CYAN),
                                ("email", "EMAIL", LILAC), ("x", "X", PINK), ("resume", "RÉSUMÉ", YELLOW)):
        font = mono(700)
        w = round(width_of(font, label, 17, 1) + 48)
        svg(f"btn-{name}.svg", w, 52, label.title(),
            rect(0, 0, w, 52, colour, 26) + text(font, label, w / 2, 32, 17, INK, anchor="middle", track=1))


def section(name, title, colour, note):
    c = rect(0, 0, 1200, 128, INK, 20) + rect(36, 36, 20, 56, colour)
    c += text(disp(850, 130), title, 80, 88, 64, PAPER)
    c += text(mono(500), note, 1164, 78, 26, colour, anchor="end")
    svg(f"t-{name}.svg", 1200, 128, title.title(), c)


def banner(name, colour, kicker, title, lines, stats, foot, diagram, label):
    c = rect(0, 0, 1200, 560, colour, 28)
    c += text(mono(700), kicker, 48, 72, 26, INK, fit=(None, 700))
    c += text(disp(900, 135), title, 44, 180, 100, INK, fit=(None, 700))
    for i, line in enumerate(lines):
        c += text(body(600), line, 48, 246 + i * 48, 36, INK)
    x = 48
    for value, caption in stats:
        c += text(disp(900, 110), value, x, 424, 64, INK, fit=(None, 340))
        c += text(mono(600), caption, x, 464, 24, INK)
        x += max(width_of(disp(900, 110), value, 64), width_of(mono(600), caption, 24)) + 56
    c += rect(48, 494, 1104, 3, INK)
    c += text(mono(600), foot, 48, 536, 24, INK, fit=(None, 1104))
    c += rect(782, 40, 370, 300, INK, 18) + f'<g transform="translate(967 190) scale(1.3)">{diagram}</g>'
    svg(f"card-{name}.svg", 1200, 560, label, c)


def small(x, y, string, size, fill, weight=500):
    return text(mono(weight), string, x, y, size, fill, anchor="middle")


def box(x, y, w, h, stroke=PAPER, extra=""):
    return rect(x, y, w, h, PANEL, 4, f'stroke="{stroke}" stroke-width="1.5" {extra}')


def flow(path, colour):
    return (f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1.8" stroke-dasharray="4 4">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-16" dur="1.2s" repeatCount="indefinite"/></path>'
            f'<circle r="5" fill="{colour}"><animateMotion path="{path}" dur="2.2s" repeatCount="indefinite"/></circle>')


def work():
    d = box(-132, -62, 88, 62) + small(-88, -38, "users", 11, PAPER, 700) + small(-88, -14, "one owner", 9, DIM)
    d += box(40, -88, 94, 52, PINK) + small(87, -58, "check-ins", 10, PAPER, 700)
    d += box(40, 20, 94, 52, PINK) + small(87, 50, "journal", 10, PAPER, 700)
    d += flow("M-44,-42 H0 V-62 H40", PINK) + flow("M-44,-20 H0 V46 H40", PINK)
    d += small(0, 100, "safe to retry", 11, PAPER)
    banner("astaraz", PINK, "DAY JOB  ·  SOFTWARE ENGINEER INTERN", "ASTARAZ",
           ["A live tarot and reader marketplace.", "Journal API, phone performance, UX."],
           [("18 ms", "SCROLL, WAS 35"),
            ("0", "SHIFT, WAS 0.264"), ("30", "MERGED PRS")],
           "Next.js · PostgreSQL · Drizzle  /  private codebase", d,
           "Astaraz, software engineer intern. Phone scroll frames from 35 to 18 ms, layout shift from 0.264 to 0, 30 merged pull requests.")

    d = box(-132, -34, 78, 68) + small(-93, -12, "steps", 11, PAPER, 700)
    d += "".join(rect(-120, y, 54, 7, PAPER, 0, f'fill-opacity="{o}"') for y, o in ((-1, .6), (12, .35), (24, .2)))
    d += box(44, -80, 90, 52, DIM, 'stroke-dasharray="5 4"') + small(89, -58, "worker A", 10, DIM) + small(89, -40, "killed", 10, DIM)
    d += box(44, 24, 90, 52, LIME) + small(89, 46, "worker B", 10, PAPER, 700) + small(89, 64, "done", 10, LIME)
    d += f'<path d="M-54,-14 H-8 V-54 H44" fill="none" stroke="{DIM}" stroke-width="1.4" stroke-dasharray="4 4"/>'
    d += flow("M-54,16 H-8 V50 H44", LIME) + small(0, 102, "another worker finishes it", 11, PAPER)
    banner("durable-flow", LIME, "CH 2  ·  WORKFLOW ENGINE", "DURABLE-FLOW",
           ["Kill a worker halfway through.", "Another one finishes the job."],
           [("536/s", "8 WORKERS, NO-OP"), ("151", "TESTS")],
           "Django · PostgreSQL · React  /  durable-flow-six.vercel.app", d,
           "durable-flow, a workflow engine on PostgreSQL. Another worker finishes the job when one is killed. 536 tasks a second on 8 workers with no-op steps, 151 tests.")

    d = box(-134, -74, 88, 128) + small(-90, -54, "menu.pdf", 9, DIM)
    d += "".join(rect(-122, y, w, 6, PAPER, 0, 'fill-opacity="0.25"') for y, w in ((-40, 64), (-26, 50), (4, 60), (20, 42), (34, 54)))
    d += rect(-125, -14, 70, 13, CYAN, 0, 'fill-opacity="0.45"')
    d += flow("M-46,-8 H24", CYAN)
    d += box(26, -74, 110, 60, CYAN) + small(81, -46, "16.50", 16, PAPER, 700) + small(81, -26, "source [1]", 9, CYAN)
    d += box(26, 4, 110, 50, DIM) + small(81, 26, "not in the", 9, DIM) + small(81, 42, "documents", 9, DIM)
    d += small(0, 96, "every answer shows why", 11, PAPER)
    banner("docsense", CYAN, "CH 3  ·  RETRIEVAL AND EVALS", "DOCSENSE",
           ["Cited answers from paperwork.", "It refuses when they don't say."],
           [("18/19", "ANSWERS CORRECT"), ("6/6", "UNANSWERABLE REFUSED")],
           "FastAPI · pgvector · Gemini  /  docsense-sandy.vercel.app", d,
           "DocSense, cited answers from documents. 18 of 19 answerable questions correct and 6 of 6 unanswerable refused, on synthetic data.")


ROWS = [
    ("FRONTEND", GREEN, ["React", "Next.js", "CSS Modules", "Tailwind CSS", "Vite"]),
    ("BACKEND", LIME, ["Node.js", "Express", "FastAPI", "Django REST", "REST", "OpenAPI", "Zod", "JWT", "Clerk"]),
    ("DATA", CYAN, ["PostgreSQL", "pgvector", "Drizzle", "Prisma", "Supabase RLS"]),
    ("LANGUAGES", LILAC, ["TypeScript", "Python", "JavaScript", "SQL", "C++", "HTML", "CSS"]),
    ("AI", PINK, ["RAG", "Vector search", "Gemini API", "Tool calling", "LLM evals", "PyTorch", "MLflow"]),
    ("SHIPPING", YELLOW, ["Playwright", "Vitest", "pytest", "pgTAP", "GitHub Actions", "Docker", "Git", "Postman",
                          "Vercel", "Render", "Neon"]),
]


def icons():
    """Label -> [x, y, markup]: each 28px icon tile and the chip corner it was drawn for."""
    return json.loads((ROOT / "scripts/icons.json").read_text())


def stack():
    tiles, font = icons(), body(600)
    out, y = [], 36
    for title, colour, names in ROWS:
        x, top, chips = 300, y, []
        for label in names:
            w = width_of(font, label, 28) + 84
            if x + w > 1172:
                x, y = 300, y + 68
            ox, oy, tile = tiles[label]
            chips.append(rect(round(x, 1), y, round(w, 1), 56, PANEL, 28))
            # The old tile starts at +4,+4 inside its chip.
            chips.append(f'<g transform="translate({x + 8:.1f} {y + 7}) scale(1.5) translate({-(ox + 4)} {-(oy + 4)})">{tile}</g>')
            chips.append(text(font, label, x + 62, y + 38, 28, PAPER))
            x += w + 12
        y += 68
        out.append(rect(28, top, 248, y - top - 12, colour, 16))
        out.append(text(mono(700), title, 48, top + 37, 24, INK))
        out += chips
        y += 10
    names = ". ".join(f"{t.title()}: {', '.join(n)}" for t, _, n in ROWS)
    svg("stack.svg", 1200, y + 14, f"Tech stack. {names}.", rect(0, 0, 1200, y + 14, INK, 24) + "".join(out))


def footer():
    c = rect(0, 0, 1200, 250, INK, 24)
    c += text(disp(900, 150), "SHIPPED WITH TESTS", 40, 112, 84, PAPER, fit=(1120, 1120))
    c += text(mono(500), SITE, 600, 172, 28, DIM, anchor="middle")
    c += bars(40, 198, 1120, 26, gap=8)
    svg("footer.svg", 1200, 250, f"Shipped with tests. {SITE}", c)


def glyphs():
    """Outlines for the daily activity graphic, which is drawn without fontTools."""
    sets = {
        "num": (disp(900, 110), "0123456789d,"),
        "mono": (mono(600), "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,·"),
    }
    data = {}
    for key, (font, chars) in sets.items():
        cmap, glyph_set = font.getBestCmap(), font.getGlyphSet()
        table = {}
        for char in chars:
            glyph = glyph_set[cmap[ord(char)]]
            pen = SVGPathPen(glyph_set)
            glyph.draw(pen)
            table[char] = [round(glyph.width), pen.getCommands()]
        data[key] = {"upm": font["head"].unitsPerEm, "glyphs": table}
    (ROOT / "scripts/glyphs.json").write_text(json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    find_fonts(sys.argv[1])
    header()
    buttons()
    section("about", "ABOUT", GREEN, "WHO")
    section("work", "SELECTED WORK", LIME, "NOW SHOWING")
    section("stack", "TECH STACK", CYAN, "THE CREW")
    section("activity", "ACTIVITY", LILAC, "LAST 12 MONTHS")
    section("contact", "CONTACT", PINK, "CALL IN")
    work()
    stack()
    footer()
    glyphs()
    print("assets/v8 drawn")
