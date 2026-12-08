"""
Builds the animated SVGs used in README.md, in a dark and a light variant.

The look follows melihyalcinkaya.com: slate/paper ground, chalk strokes with a
rough edge, one ember accent. Fonts are embedded so the SVGs render the same
inside GitHub's <img> tags. Animations use SMIL (works in <img> SVGs in every
major browser) and switch off for prefers-reduced-motion.

    python scripts/build.py
"""

import base64
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
OUT = ROOT / "assets"

THEMES = {
    "dark": dict(ground="#1a1b1d", chalk="#edeef0", dim="#a2a3a6", faint="#4a4b4e", ember="#ff8a3d", ink="#ff9a55", card="#202124"),
    "light": dict(ground="#f2f0eb", chalk="#262628", dim="#67676a", faint="#c9c6bf", ember="#ff8a3d", ink="#c4560f", card="#ebe8e1"),
}

# ---------------------------------------------------------------- fonts

FACES = {
    # family, style, weight, files (latin first, then latin-ext for Turkish letters)
    "sans": ("AHN", "normal", 400, ["next-latin-400-normal", "next-latin-ext-400-normal"]),
    "sans-i": ("AHN", "italic", 400, ["next-latin-400-italic", "next-latin-ext-400-italic"]),
    "sans-b": ("AHN", "normal", 600, ["next-latin-600-normal"]),
    "mono": ("AHM", "normal", 400, ["mono-latin-400-normal"]),
}
RANGES = {"latin": "U+0000-00FF,U+2000-206F,U+2190-21FF,U+2713", "latin-ext": "U+0100-024F"}


def font_css(*faces):
    css = []
    for key in faces:
        fam, style, weight, files = FACES[key]
        for f in files:
            data = base64.b64encode((FONTS / f"atkinson-hyperlegible-{f}.woff2").read_bytes()).decode()
            rng = RANGES["latin-ext" if "latin-ext" in f else "latin"]
            css.append(
                f"@font-face{{font-family:{fam};font-style:{style};font-weight:{weight};"
                f"unicode-range:{rng};src:url(data:font/woff2;base64,{data}) format('woff2')}}"
            )
    return "".join(css)


_metrics = {}


def width(text, key, size):
    """Advance width of text in px, read from the embedded font files."""
    if key not in _metrics:
        cmap, adv, upm = {}, {}, 1000
        for f in FACES[key][3]:
            font = TTFont(FONTS / f"atkinson-hyperlegible-{f}.woff2")
            upm = font["head"].unitsPerEm
            for cp, glyph in font.getBestCmap().items():
                cmap.setdefault(cp, font["hmtx"][glyph][0])
        _metrics[key] = (cmap, upm)
    cmap, upm = _metrics[key]
    return sum(cmap.get(ord(c), upm * 0.55) for c in text) * size / upm


def wrap(text, key, size, max_w):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if width(trial, key, size) > max_w and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


# ---------------------------------------------------------------- shared bits

def defs(t):
    return f"""
  <filter id="chalk" x="-5%" y="-20%" width="110%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="2" result="edge"/>
    <feDisplacementMap in="SourceGraphic" in2="edge" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="rough"/>
    <feTurbulence type="fractalNoise" baseFrequency="1.8" numOctaves="1" seed="9" result="grain"/>
    <feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3 0 0 0 0.15" result="ga"/>
    <feComposite in="rough" in2="ga" operator="in"/>
  </filter>
  <filter id="rough" x="-5%" y="-30%" width="110%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="4" result="edge"/>
    <feDisplacementMap in="SourceGraphic" in2="edge" scale="4" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <!-- a straight vertical line has a zero-width bounding box, so the rope needs a user-space filter region -->
  <filter id="rope" filterUnits="userSpaceOnUse" x="-400" y="0" width="1700" height="1300">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="4" result="edge"/>
    <feDisplacementMap in="SourceGraphic" in2="edge" scale="4" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="dust">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>
    <feColorMatrix type="matrix" values="0 0 0 0 {int(t['chalk'][1:3],16)/255:.3f}  0 0 0 0 {int(t['chalk'][3:5],16)/255:.3f}  0 0 0 0 {int(t['chalk'][5:7],16)/255:.3f}  0 0 0 -2.2 1.25"/>
  </filter>"""


def svg(w, h, t, body, fonts, extra_css="", title=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style>{font_css(*fonts)}
.s{{font-family:AHN,system-ui,sans-serif}} .m{{font-family:AHM,ui-monospace,monospace}}
.c{{fill:{t['chalk']}}} .d{{fill:{t['dim']}}} .e{{fill:{t['ember']}}} .k{{fill:{t['ink']}}}
.in{{opacity:0;animation:in .7s ease-out forwards}}
@keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
{extra_css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
</style>
<defs>{defs(t)}</defs>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t['ground']}" stroke="{t['faint']}"/>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" filter="url(#dust)" opacity="0.05"/>
{body}
</svg>"""


def rule(x, y, w, t, delay, color=None, seed_off=0):
    """A hand-drawn chalk line that wipes in from the left."""
    c = color or t["chalk"]
    pts = f"{x},{y-2+seed_off%2} {x+w},{y-1} {x+w+1},{y+3} {x+1},{y+3-seed_off%2}"
    cid = f"rw{x}{y}{seed_off}"
    return f"""<clipPath id="{cid}"><rect x="{x-2}" y="{y-8}" width="0" height="16">
  <animate attributeName="width" from="0" to="{w+6}" begin="{delay}s" dur="0.9s" fill="freeze" calcMode="spline" keySplines="0.3 0 0.2 1" keyTimes="0;1"/></rect></clipPath>
<polygon points="{pts}" fill="{c}" filter="url(#rough)" clip-path="url(#{cid})" opacity="0.85"/>"""


# ---------------------------------------------------------------- header

ROLES = [
    "backend & system optimisation",
    ".NET 8 · Python · Docker",
    "semantic cache · queues · streams",
    "bridging AI and deterministic systems",
]


def typewriter(x, y, size, t):
    """Types, holds and deletes each phrase in turn; one shared caret follows the text."""
    cw = width("M", "mono", size)
    per_char, hold, gap = 0.07, 1.8, 0.35
    segs = []  # (phrase index, list of (time, chars))
    clock = 0.0
    for i, p in enumerate(ROLES):
        steps = []
        for n in range(len(p) + 1):
            steps.append((clock + n * per_char, n))
        clock += len(p) * per_char + hold
        for n in range(len(p) - 1, -1, -1):
            clock += per_char * 0.45
            steps.append((clock, n))
        clock += gap
        segs.append((i, steps))
    total = clock

    out = []
    caret_t, caret_x = [], []
    for i, steps in segs:
        p = ROLES[i]
        times = [0.0] + [s[0] for s in steps] + [total]
        vals = [0] + [s[1] for s in steps] + [0]
        # discrete keyTimes must be strictly increasing and start at 0
        kt, kv = [], []
        for tm, v in zip(times, vals):
            f = round(tm / total, 5)
            if kt and f <= kt[-1]:
                kv[-1] = v
                continue
            kt.append(f)
            kv.append(v)
        widths = ";".join(f"{v * cw + 1:.1f}" for v in kv)
        out.append(
            f'<clipPath id="tw{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">'
            f'<animate attributeName="width" values="{widths}" keyTimes="{";".join(map(str, kt))}" '
            f'dur="{total:.2f}s" begin="1.6s" repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>'
            f'<text x="{x}" y="{y}" class="m c" font-size="{size}" clip-path="url(#tw{i})">{escape(p)}</text>'
        )
        caret_t += [s[0] for s in steps]
        caret_x += [x + s[1] * cw for s in steps]
    kt, kv = [0.0], [x]
    for tm, cx in sorted(zip(caret_t, caret_x)):
        f = round(tm / total, 5)
        if f <= kt[-1]:
            kv[-1] = cx
            continue
        kt.append(f)
        kv.append(cx)
    out.append(
        f'<rect y="{y - size * 0.78}" width="{cw * 0.62:.1f}" height="{size * 0.95:.1f}" fill="{t["ember"]}" x="{x}">'
        f'<animate attributeName="x" values="{";".join(f"{v:.1f}" for v in kv)}" keyTimes="{";".join(map(str, kt))}" '
        f'dur="{total:.2f}s" begin="1.6s" repeatCount="indefinite" calcMode="discrete"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="0.9s" repeatCount="indefinite"/></rect>'
    )
    return "\n".join(out)


def header(t):
    W, H = 840, 290
    # the M/Y mark from the site's icon, scaled into a 190px box
    s = 0.5
    strokes = [
        "283,290 308,282 307,523 286,527",
        "287,297 306,282 447,458 428,474",
        "433,463 582,286 594,295 445,474",
        "574,290 596,282 598,520 576,524",
        "231,531 652,521 653,531 232,542",
    ]
    mark = "".join(
        f'<polygon points="{p}" class="c in" style="animation-delay:{0.15 + i * 0.16:.2f}s"/>' for i, p in enumerate(strokes)
    )
    # rope and bob swing like a plumb line coming to rest, then keep a slow sway
    rope = f"""<g>
    <animateTransform attributeName="transform" type="rotate" values="0 437 468;9 437 468;-6 437 468;4 437 468;-3 437 468;3 437 468;-3 437 468"
      keyTimes="0;0.12;0.26;0.4;0.55;0.78;1" dur="9s" repeatCount="indefinite" calcMode="spline"
      keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1"/>
    <path d="M437 468 L437 668" stroke="{t['chalk']}" stroke-width="7" stroke-linecap="round" filter="url(#rope)"/>
    <circle cx="437" cy="690" r="25" fill="{t['ember']}"/>
  </g>"""
    logo = f'<g transform="translate(26 30) scale({s}) translate(-231 -282)"><g filter="url(#chalk)">{mark}</g>{rope}</g>'

    nx = 272
    name = f"""
<clipPath id="nm"><rect x="{nx - 6}" y="30" width="0" height="160">
  <animate attributeName="width" from="0" to="600" begin="0.5s" dur="1.3s" fill="freeze" calcMode="spline" keySplines="0.25 0 0.15 1" keyTimes="0;1"/></rect></clipPath>
<g clip-path="url(#nm)" filter="url(#chalk)">
  <text x="{nx}" y="96" class="s c" font-size="60" letter-spacing="-0.9">Eyyüp Melih</text>
  <text x="{nx}" y="158" class="s c" font-size="60" font-style="italic" letter-spacing="-0.9">Yalçınkaya</text>
</g>"""
    role_y = 222
    body = (
        logo
        + name
        + rule(nx - 4, 182, 530, t, 1.4)
        + f'<text x="{nx}" y="{role_y}" class="m e" font-size="19">&gt;</text>'
        + typewriter(nx + 22, role_y, 19, t)
        + f'<text x="{nx}" y="262" class="s d in" font-size="15" style="animation-delay:2s">computer engineer · akdeniz university · melihyalcinkaya.com</text>'
    )
    return svg(W, H, t, body, ["sans", "sans-i", "mono"], title="Eyyüp Melih Yalçınkaya: computer engineer, backend and system optimisation")


# ---------------------------------------------------------------- chatbot request path

def pipeline(t):
    W, H = 840, 300
    top, low = 120, 232
    nodes = [  # label, x, y, mine
        ("browser", 62, top, False),
        (".NET API", 192, top, False),
        ("semantic cache", 340, top, True),
        ("RabbitMQ", 492, top, True),
        ("FastAPI", 628, top, False),
        ("vLLM", 762, top, False),
        ("Qdrant", 628, 52, True),
        ("Redis Streams", 412, low, True),
    ]
    dur = 10.0
    lines, boxes = [], []
    x0, x1 = nodes[0][1], nodes[5][1]
    lines.append(f'<path d="M{x0} {top} H{x1}" stroke="{t["faint"]}" stroke-width="2" fill="none"/>')
    lines.append(f'<path d="M628 {top} V52" stroke="{t["faint"]}" stroke-width="2" fill="none"/>')
    ret = f"M{x1} {top} V{low} H{x0} V{top}"
    lines.append(f'<path d="{ret}" stroke="{t["faint"]}" stroke-width="2" fill="none" stroke-dasharray="2 6" stroke-linecap="round"/>')

    # while the dot is inside a node, the node's outline lights up
    glow_at = {
        "browser": [(0.0, 0.04), (0.86, 0.98)],
        ".NET API": [(0.09, 0.11)],
        "semantic cache": [(0.155, 0.255)],
        "RabbitMQ": [(0.315, 0.395)],
        "FastAPI": [(0.455, 0.565)],
        "Qdrant": [(0.505, 0.52)],
        "vLLM": [(0.615, 0.66)],
        "Redis Streams": [(0.68, 0.86)],
    }
    glows = []
    for label, x, y, mine in nodes:
        w = width(label, "mono", 13) + 26
        for a, b in glow_at[label]:
            kt = sorted({0.0, max(a - 0.005, 0.0), a, b, min(b + 0.005, 1.0), 1.0})
            vals = ["1" if a <= k < b or (k == a) else "0" for k in kt]
            glows.append(
                f'<rect x="{x - w / 2:.1f}" y="{y - 16}" width="{w:.1f}" height="32" rx="9" fill="none" stroke="{t["ember"]}" stroke-width="2.2" opacity="0">'
                f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(f"{k:.3f}" for k in kt)}" dur="{dur}s" repeatCount="indefinite"/></rect>'
            )
        dash = "" if mine else ' stroke-dasharray="5 4"'
        sw = 2 if mine else 1.4
        col = t["chalk"] if mine else t["dim"]
        boxes.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - 16}" width="{w:.1f}" height="32" rx="9" fill="{t["ground"]}" stroke="{col}" stroke-width="{sw}"{dash}/>'
            f'<text x="{x}" y="{y + 4.5}" text-anchor="middle" class="m {"c" if mine else "d"}" font-size="13">{escape(label)}</text>'
        )

    def frac(x):
        return (x - x0) / (x1 - x0)

    # the question: browser -> api -> cache (miss) -> queue -> fastapi -> (qdrant ping) -> vllm
    stops = [(0.3, 0), (1.0, frac(192)), (1.6, frac(340)), (2.5, frac(340)), (3.2, frac(492)), (3.9, frac(492)), (4.6, frac(628)), (5.6, frac(628)), (6.2, 1.0)]
    kt = [0.0] + [s[0] / dur for s in stops] + [1.0]
    kp = [0.0] + [s[1] for s in stops] + [1.0]
    q = (
        f'<circle r="7" fill="{t["ember"]}"><animateMotion path="M{x0} {top} H{x1}" dur="{dur}s" repeatCount="indefinite" '
        f'keyTimes="{";".join(f"{v:.4f}" for v in kt)}" keyPoints="{";".join(f"{v:.4f}" for v in kp)}" calcMode="linear"/>'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.03;0.62;0.63;1" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )
    # vector search: a second dot goes up to Qdrant and back while the question waits
    ping = (
        f'<circle r="5" fill="{t["ember"]}"><animateMotion path="M628 {top} V52 V{top}" dur="{dur}s" repeatCount="indefinite" '
        f'keyTimes="0;0.47;0.55;1" keyPoints="0;0;1;1" calcMode="linear"/>'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.469;0.47;0.55;0.551;1" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )
    # tokens stream back over Redis Streams
    toks = []
    for i in range(6):
        a = 0.63 + i * 0.035
        b = a + 0.2
        toks.append(
            f'<circle r="4" fill="{t["ink"]}"><animateMotion path="{ret}" dur="{dur}s" repeatCount="indefinite" '
            f'keyTimes="0;{a:.3f};{b:.3f};1" keyPoints="0;0;1;1" calcMode="linear"/>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{a - 0.001:.3f};{a:.3f};{b:.3f};{b + 0.001:.3f};1" dur="{dur}s" repeatCount="indefinite"/></circle>'
        )

    def flash(text, x, y, a, b, cls="k"):
        return (
            f'<text x="{x}" y="{y}" text-anchor="middle" class="m {cls}" font-size="12" opacity="0">{escape(text)}'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{a:.3f};{a + 0.01:.3f};{b:.3f};{b + 0.01:.3f};1" dur="{dur}s" repeatCount="indefinite"/></text>'
        )

    notes = (
        flash("miss → queue it", 340, top + 34, 0.16, 0.26)
        + flash("retry · dead letter", 492, top + 34, 0.32, 0.4)
        + flash("vector search", 740, 56, 0.47, 0.56)
        + flash("token by token", 590, low + 30, 0.64, 0.84)
        + flash("answer ✓", 62, top - 28, 0.86, 0.98, "e")
    )
    title = (
        f'<text x="28" y="44" class="s c" font-size="20">A question\'s path through chat.akdeniz.edu.tr</text>'
        f'<text x="28" y="68" class="s d" font-size="14">Akdeniz University\'s RAG assistant, served from its own AI server</text>'
    )
    legend = (
        f'<rect x="28" y="{H - 30}" width="22" height="12" rx="4" fill="none" stroke="{t["chalk"]}" stroke-width="2"/>'
        f'<text x="58" y="{H - 20}" class="s d" font-size="13">built by me</text>'
        f'<rect x="150" y="{H - 30}" width="22" height="12" rx="4" fill="none" stroke="{t["dim"]}" stroke-width="1.4" stroke-dasharray="5 4"/>'
        f'<text x="180" y="{H - 20}" class="s d" font-size="13">rest of the team\'s system</text>'
    )
    # dots travel under the boxes, so they read as entering and leaving each part
    body = title + "".join(lines) + q + ping + "".join(toks) + "".join(boxes) + "".join(glows) + notes + legend
    return svg(W, H, t, body, ["sans", "mono"], title="Animated diagram of a question's path through the Akdeniz University chat assistant")


# ---------------------------------------------------------------- project cards

PROJECTS = [
    ("01", "Vaultpane", "Finds the databases running in Docker and shows what's inside, without sending raw data to AI.", "FastAPI · Docker · Redis · PostgreSQL", "radar"),
    ("02", "Public Transport", "Card payments over RabbitMQ, an API gateway and live vehicle positions.", ".NET 8 · Clean Architecture · RabbitMQ", "route"),
    ("03", "Traffic CVD", "Finds traffic lights with YOLO and recolours them for colour-blind drivers.", "YOLO · OpenCV · Python", "light"),
    ("04", "Vefat Takip", "Hourly scraper on GitHub Actions with duplicate-free records and email alerts.", "Python · BeautifulSoup · Actions", "clock"),
]


def motif(kind, cx, cy, t):
    c, e, f = t["chalk"], t["ember"], t["faint"]
    if kind == "radar":
        return f"""<g>
  <circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="{f}" stroke-width="1.5"/>
  <circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="{f}" stroke-width="1.5"/>
  <path d="M{cx} {cy} L{cx} {cy - 34}" stroke="{e}" stroke-width="2.5" stroke-linecap="round">
    <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="3.2s" repeatCount="indefinite"/></path>
  {''.join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="4" fill="{c}" opacity="0"><animate attributeName="opacity" values="0;0;1;0.25;0" keyTimes="0;{k:.2f};{k + 0.04:.2f};{k + 0.5:.2f};1" dur="3.2s" repeatCount="indefinite"/></circle>' for dx, dy, k in [(16, -18, 0.1), (-22, 8, 0.7), (10, 24, 0.42)])}
</g>"""
    if kind == "route":
        path = f"M{cx - 38} {cy + 22} C{cx - 20} {cy + 22} {cx - 22} {cy - 18} {cx} {cy - 10} S{cx + 18} {cy - 30} {cx + 38} {cy - 26}"
        return f"""<path d="{path}" fill="none" stroke="{f}" stroke-width="3" stroke-dasharray="1 7" stroke-linecap="round"/>
  {''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{c}" stroke-width="2"/>' for x, y in [(cx - 38, cy + 22), (cx, cy - 10), (cx + 38, cy - 26)])}
  <rect x="-7" y="-5" width="14" height="10" rx="3" fill="{e}"><animateMotion path="{path}" dur="4s" repeatCount="indefinite" rotate="auto"
    keyTimes="0;0.15;0.45;0.6;0.9;1" keyPoints="0;0;0.5;0.5;1;1" calcMode="linear"/></rect>"""
    if kind == "light":
        lamps = []
        # red, amber, green; the daltonized frame swaps hues a colour-blind eye can tell apart
        normal = ["#e5484d", "#f5a524", "#30a46c"]
        dalton = ["#ff5fa2", "#f5d524", "#2fa0d6"]
        for i in range(3):
            on = ";".join(
                (normal[i] if (j // 2) == i and j % 2 == 0 else dalton[i] if (j // 2) == i else f) for j in range(6)
            ) + f";{normal[0] if i == 0 else f}"
            lamps.append(
                f'<circle cx="{cx}" cy="{cy - 24 + i * 24}" r="9" fill="{f}"><animate attributeName="fill" values="{on}" dur="6s" repeatCount="indefinite" calcMode="discrete"/></circle>'
            )
        return f'<rect x="{cx - 17}" y="{cy - 40}" width="34" height="80" rx="11" fill="none" stroke="{c}" stroke-width="2"/>' + "".join(lamps)
    if kind == "clock":
        ticks = "".join(
            f'<line x1="{cx}" y1="{cy - 33}" x2="{cx}" y2="{cy - 28}" stroke="{c}" stroke-width="2" transform="rotate({a} {cx} {cy})"/>' for a in range(0, 360, 30)
        )
        return f"""<circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="{f}" stroke-width="1.5"/>{ticks}
  <line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - 24}" stroke="{e}" stroke-width="3" stroke-linecap="round">
    <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="5s" repeatCount="indefinite"/></line>
  <circle cx="{cx}" cy="{cy}" r="3.5" fill="{c}"/>
  <path d="M{cx + 22} {cy - 48} h20 v14 h-20 z M{cx + 22} {cy - 48} l10 8 l10 -8" fill="none" stroke="{e}" stroke-width="2" stroke-linejoin="round" opacity="0">
    <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.02;0.3;0.36;1" dur="5s" repeatCount="indefinite"/></path>"""
    return ""


def card(p, t):
    W, H = 410, 186
    num, name, desc, stack, kind = p
    lines = wrap(desc, "sans", 14.5, 262)
    text = "".join(f'<text x="24" y="{96 + i * 21}" class="s d" font-size="14.5">{escape(l)}</text>' for i, l in enumerate(lines))
    body = f"""
<text x="24" y="40" class="m e" font-size="13">{num}</text>
<g filter="url(#chalk)"><text x="24" y="70" class="s c" font-size="25" font-weight="600">{escape(name)}</text></g>
{rule(24, 80, width(name, "sans-b", 25), t, 0.3, color=t["ember"])}
{text}
<text x="24" y="{H - 22}" class="m d" font-size="12">{escape(stack)}</text>
{motif(kind, 340, 78, t)}"""
    return svg(W, H, t, body, ["sans", "sans-b", "mono"], title=f"{name}: {desc}")


# ---------------------------------------------------------------- stack

STACK = [
    ("backend", ["C#", ".NET 8", "Python", "FastAPI", "Flask"]),
    ("data", ["PostgreSQL", "Redis", "Qdrant", "pgvector", "RabbitMQ"]),
    ("AI", ["RAG", "vLLM", "semantic cache", "YOLO", "OpenCV"]),
    ("ops", ["Docker", "GitHub Actions", "Linux", "Next.js"]),
]


def stack(t):
    W, H = 840, 210
    rows = []
    for i, (label, items) in enumerate(STACK):
        y = 52 + i * 42
        rows.append(f'<text x="28" y="{y}" class="m e in" font-size="14" style="animation-delay:{i * 0.15:.2f}s">{escape(label)}</text>')
        x = 128
        for j, it in enumerate(items):
            w = width(it, "sans", 17)
            d = 0.2 + i * 0.15 + j * 0.08
            rows.append(f'<text x="{x}" y="{y}" class="s c in" font-size="17" style="animation-delay:{d:.2f}s">{escape(it)}</text>')
            x += w
            if j < len(items) - 1:
                rows.append(f'<circle cx="{x + 11:.1f}" cy="{y - 5}" r="2" fill="{t["ember"]}"/>')
            x += 22
    # small text stays unfiltered: the chalk edge would make it hard to read
    body = "".join(rows) + rule(128, 188, 560, t, 0.9, color=t["faint"])
    return svg(W, H, t, body, ["sans", "mono"], title="Stack: C#, .NET 8, Python, FastAPI, PostgreSQL, Redis, Qdrant, RabbitMQ, RAG, vLLM, Docker")


# ---------------------------------------------------------------- main

def main():
    OUT.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        (OUT / f"header-{mode}.svg").write_text(header(t), encoding="utf-8")
        (OUT / f"pipeline-{mode}.svg").write_text(pipeline(t), encoding="utf-8")
        (OUT / f"stack-{mode}.svg").write_text(stack(t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"card-{p[4]}-{mode}.svg").write_text(card(p, t), encoding="utf-8")
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:28} {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
