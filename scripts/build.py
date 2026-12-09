"""
Builds the animated terminal-style SVGs used in README.md, dark and light.

Everything is set in Geist Mono (embedded, so it renders the same in GitHub's
<img> tags) on a fixed character grid. Animation is SMIL, which runs inside
<img> SVGs in every major browser.

    python scripts/build.py
"""

import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
OUT = ROOT / "assets"

THEMES = {
    "dark": dict(
        bg="#0a0d0b", panel="#0d120f", bar="#151b17", border="#24302a", text="#c8d3ca", dim="#66746a",
        green="#3ddc84", amber="#ffb347", cyan="#5ccfe6", magenta="#d68cff", red="#ff6b6b", glow=True,
    ),
    "light": dict(
        bg="#f6f4ee", panel="#fbfaf6", bar="#ebe8df", border="#d4d0c4", text="#1d2620", dim="#7b8379",
        green="#16803c", amber="#b26a00", cyan="#0b7896", magenta="#8a3fc7", red="#c43d3d", glow=False,
    ),
}

SIZE = 14          # font size
CW = SIZE * 0.6    # Geist Mono advance is 600/1000 em
LH = 21            # line height
PAD = 22           # inner padding
BAR = 34           # title bar height


def font_css():
    css = []
    for f, rng in [("latin", "U+0000-00FF,U+2000-206F"), ("latin-ext", "U+0100-024F")]:
        data = base64.b64encode((FONTS / f"geist-mono-{f}.woff2").read_bytes()).decode()
        css.append(f"@font-face{{font-family:GM;font-weight:100 900;unicode-range:{rng};src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return "".join(css)


FONT_CSS = font_css()


def window(w, h, t, title, body, label):
    """A terminal window: title bar with traffic lights, CRT scanlines on the dark theme."""
    glow = (
        '<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        if t["glow"]
        else '<filter id="glow"><feMerge><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    scan = (
        f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.28"/></pattern>'
        f'<rect x="1" y="{BAR}" width="{w - 2}" height="{h - BAR - 1}" fill="url(#scan)" pointer-events="none"/>'
        if t["glow"]
        else ""
    )
    dots = "".join(f'<circle cx="{20 + i * 18}" cy="{BAR / 2}" r="5.5" fill="{c}"/>' for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<style>{FONT_CSS}
text{{font-family:GM,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:{SIZE}px;white-space:pre}}
.t{{fill:{t['text']}}} .d{{fill:{t['dim']}}} .g{{fill:{t['green']}}} .a{{fill:{t['amber']}}} .c{{fill:{t['cyan']}}} .m{{fill:{t['magenta']}}} .r{{fill:{t['red']}}} .b{{font-weight:600}}
</style>
<defs>{glow}<clipPath id="win"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11"/></clipPath></defs>
<g clip-path="url(#win)">
<rect width="{w}" height="{h}" fill="{t['panel']}"/>
<rect width="{w}" height="{BAR}" fill="{t['bar']}"/>
<line x1="0" y1="{BAR}" x2="{w}" y2="{BAR}" stroke="{t['border']}"/>
{dots}
<text x="{w / 2}" y="{BAR / 2 + 5}" text-anchor="middle" class="d" font-size="13">{escape(title)}</text>
{body}
{scan}
</g>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="{t['border']}"/>
</svg>"""


LINE_OFFSET = [0.0]  # lets the project cards push their demo down a line


def row(col, line):
    """x, y for a character cell."""
    return PAD + col * CW, BAR + PAD + 4 + (line + LINE_OFFSET[0]) * LH


def spans(parts):
    """[(text, class)] -> tspans."""
    return "".join(f'<tspan class="{c}">{escape(s)}</tspan>' for s, c in parts)


def appear(at, dur=None, until=None):
    """Hidden until `at` seconds. With dur, it loops: visible from at to until (or the end) of every cycle."""
    if dur is None:
        return f'<set attributeName="opacity" to="1" begin="{at:.2f}s" fill="freeze"/>'
    a = at / dur
    b = (until if until is not None else dur - 0.15) / dur
    return (
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{a:.4f};{a + 0.0005:.4f};{b:.4f};{b + 0.0005:.4f};1" '
        f'dur="{dur}s" repeatCount="indefinite"/>'
    )


def out_line(col, line, parts, at, dur=None, until=None, glow=False):
    x, y = row(col, line)
    f = ' filter="url(#glow)"' if glow else ""
    return f'<text x="{x:.1f}" y="{y}" opacity="0"{f}>{spans(parts)}{appear(at, dur, until)}</text>'


def typed(col, line, prompt, cmd, start, t, speed=0.055, dur=None, until=None, cursor_after=False):
    """A prompt, then the command typed one character at a time behind a moving block cursor."""
    x, y = row(col, line)
    plen = sum(len(s) for s, _ in prompt)
    px = x + plen * CW
    n = len(cmd)
    end = start + n * speed
    cid = f"ty{int(line * 10)}{col}{int(start * 100)}"
    if dur is None:
        if n:
            widths = ";".join(f"{i * CW:.1f}" for i in range(n + 1))
            anim = f'<animate attributeName="width" values="{widths}" begin="{start:.2f}s" dur="{n * speed:.2f}s" calcMode="discrete" fill="freeze"/>'
            cx = ";".join(f"{px + i * CW:.1f}" for i in range(n + 1))
            move = f'<animate attributeName="x" values="{cx}" begin="{start:.2f}s" dur="{n * speed:.2f}s" calcMode="discrete" fill="freeze"/>'
        else:
            anim = move = ""
        after = (
            f'<animate attributeName="opacity" values="1;0" dur="1s" begin="{end:.2f}s" repeatCount="indefinite" calcMode="discrete"/>'
            if cursor_after
            else f'<set attributeName="opacity" to="0" begin="{end + 0.25:.2f}s"/>'
        )
        caret = (
            f'<rect x="{px:.1f}" y="{y - SIZE + 2}" width="{CW:.1f}" height="{SIZE + 3}" fill="{t["green"]}" opacity="0">'
            f'<set attributeName="opacity" to="1" begin="{max(start - 0.5, 0):.2f}s"/>{move}{after}</rect>'
        )
        vis = f'<set attributeName="opacity" to="1" begin="{max(start - 0.5, 0):.2f}s" fill="freeze"/>'
        end_w = f"{n * CW:.1f}" if not n else "0"
    else:
        # looping variant: width steps inside one repeating cycle
        stop = (until or dur - 0.15)
        kt = [0.0] + [(start + i * speed) / dur for i in range(n + 1)] + [stop / dur, 1.0]
        vals = [0] + list(range(n + 1)) + [0, 0]
        k = ";".join(f"{v:.4f}" for v in kt)
        anim = f'<animate attributeName="width" values="{";".join(f"{v * CW:.1f}" for v in vals)}" keyTimes="{k}" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/>'
        hide = (end + 0.3) / dur
        caret = (
            f'<rect y="{y - SIZE + 2}" width="{CW:.1f}" height="{SIZE + 3}" fill="{t["green"]}" x="{px:.1f}">'
            f'<animate attributeName="x" values="{";".join(f"{px + v * CW:.1f}" for v in vals)}" keyTimes="{k}" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/>'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{hide:.4f};{hide + 0.0005:.4f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )
        vis = appear(0, dur, until)
        end_w = "0"
    clip = f'<clipPath id="{cid}"><rect x="{px:.1f}" y="{y - SIZE - 2}" height="{SIZE + 8}" width="{end_w}">{anim}</rect></clipPath>'
    return (
        clip
        + f'<g opacity="0">{vis}<text x="{x:.1f}" y="{y}">{spans(prompt)}</text>'
        + f'<text x="{px:.1f}" y="{y}" class="t" clip-path="url(#{cid})">{escape(cmd)}</text></g>'
        + caret
    )


PROMPT = [("melih@akdeniz", "g b"), (":", "d"), ("~", "c"), ("$ ", "d")]


# ---------------------------------------------------------------- header: neofetch

# The M/Y mark as a pixel grid: M, its V meeting a plumb line, and the bob.
LOGO = [
    "##.........##",
    "###.......###",
    "##.#.....#.##",
    "##..#...#..##",
    "##...#.#...##",
    "##....#....##",
    "##....#....##",
    "#############",
    "......#......",
    "......#......",
    ".....ooo.....",
    ".....ooo.....",
]


def logo(x0, y0, cell, t, start):
    rects = []
    for r, line in enumerate(LOGO):
        for c, ch in enumerate(line):
            if ch == ".":
                continue
            col = t["amber"] if ch == "o" else t["green"]
            rects.append(
                f'<rect x="{x0 + c * cell:.1f}" y="{y0 + r * cell:.1f}" width="{cell - 1.2:.1f}" height="{cell - 1.2:.1f}" rx="1.5" fill="{col}" opacity="0">'
                f'<set attributeName="opacity" to="1" begin="{start + r * 0.07:.2f}s" fill="freeze"/></rect>'
            )
    return f'<g filter="url(#glow)">{"".join(rects)}</g>'


INFO = [
    [("melih", "g b"), ("@", "d"), ("akdeniz", "g b")],
    [("-------------", "d")],
    [("Name", "a b"), (":   Eyyüp Melih Yalçınkaya", "t")],
    [("Role", "a b"), (":   Computer Engineer", "t")],
    [("Focus", "a b"), (":  backend & system optimisation", "t")],
    [("Uni", "a b"), (":    Akdeniz University, Computer Eng.", "t")],
    [("Stack", "a b"), (":  C# · .NET 8 · Python · FastAPI", "t")],
    [("Data", "a b"), (":   PostgreSQL · Redis · Qdrant · RabbitMQ", "t")],
    [("Infra", "a b"), (":  Docker · vLLM · GitHub Actions", "t")],
    [("Motto", "a b"), (":  a bridge between AI and deterministic systems", "t")],
    [("Web", "a b"), (":    melihyalcinkaya.com", "c")],
]


def header(t):
    W = 840
    H = BAR + PAD * 2 + (len(INFO) + 4.6) * LH
    body = [typed(0, 0, PROMPT, "neofetch", 0.6, t)]
    out_at = 0.6 + len("neofetch") * 0.055 + 0.35
    x, y = row(0, 1.4)
    body.append(logo(x + 6, y - 8, 15, t, out_at))
    info_col = 25
    for i, parts in enumerate(INFO):
        body.append(out_line(info_col, i + 1.4, parts, out_at + 0.25 + i * 0.09))
    # the colour palette row neofetch ends with
    sw_at = out_at + 0.25 + len(INFO) * 0.09
    cx, cy = row(info_col, len(INFO) + 1.9)
    pal = [t["red"], t["amber"], t["green"], t["cyan"], "#5b8cff", t["magenta"], t["text"], t["dim"]]
    for i, c in enumerate(pal):
        body.append(
            f'<rect x="{cx + i * CW * 3:.1f}" y="{cy - SIZE + 1}" width="{CW * 3 - 2:.1f}" height="{SIZE + 2}" rx="2" fill="{c}" opacity="0">'
            f'<set attributeName="opacity" to="1" begin="{sw_at + i * 0.05:.2f}s" fill="freeze"/></rect>'
        )
    body.append(typed(0, len(INFO) + 3.4, PROMPT, "", sw_at + 0.6, t, cursor_after=True))
    return window(W, H, t, "melih@akdeniz: ~ — zsh", "\n".join(body),
                  "Terminal running neofetch for Eyyüp Melih Yalçınkaya, computer engineer: backend and system optimisation with C#, .NET 8, Python, PostgreSQL, Redis, Qdrant, RabbitMQ and Docker")


# ---------------------------------------------------------------- request logs

SVC = {"api": "c", "cache": "m", "rabbitmq": "a", "fastapi": "g", "qdrant": "m", "vllm": "g", "streams": "a"}


def log(svc, parts):
    return [(f"{svc:<9}", SVC[svc] + " b"), ("| ", "d")] + parts


TOKENS = 14
LOGS = [
    (1.4, log("api", [("POST /ask ", "t"), ('"staj defteri ne zaman teslim?"', "a")])),
    (2.1, log("cache", [("semantic lookup ", "t"), ("-> ", "d"), ("MISS", "r b")])),
    (2.8, log("rabbitmq", [("publish ", "t"), ("q.ask", "c"), ("  retry + dead letter on", "d")])),
    (3.5, log("fastapi", [("consume ", "t"), ("q.ask", "c")])),
    (4.1, log("qdrant", [("vector search ", "t"), ("regulation chunks", "d")])),
    (4.8, log("vllm", [("generate ", "t"), ("on the university's own server", "d")])),
    (5.4, "tokens"),
    (6.9, log("api", [("SSE ", "t"), ("done", "g b"), ("  answer cached", "d")])),
    (8.4, log("api", [("POST /ask ", "t"), ('"staj defterini ne zaman veriyoruz?"', "a")])),
    (9.1, log("cache", [("semantic lookup ", "t"), ("-> ", "d"), ("HIT", "g b"), ("  same meaning, new words", "d")])),
    (9.7, log("api", [("SSE ", "t"), ("done", "g b"), ("  no model call", "d")])),
]


def logs(t):
    W = 840
    dur = 14.0
    H = BAR + PAD * 2 + (len(LOGS) + 1.6) * LH
    body = [typed(0, 0, PROMPT, "docker compose logs -f", 0.2, t, speed=0.03, dur=dur)]
    for i, (at, parts) in enumerate(LOGS):
        if parts == "tokens":
            # tokens arrive one by one over Redis Streams
            pre = log("streams", [("XADD answer ", "t")])
            body.append(out_line(0, i + 1.2, pre, at, dur))
            x, y = row(0, i + 1.2)
            base = x + sum(len(s) for s, _ in pre) * CW
            for k in range(TOKENS):
                body.append(
                    f'<rect x="{base + k * CW:.1f}" y="{y - SIZE + 3}" width="{CW - 2:.1f}" height="{SIZE - 1}" rx="1" fill="{t["amber"]}" opacity="0">{appear(at + 0.09 * k, dur)}</rect>'
                )
            continue
        body.append(out_line(0, i + 1.2, parts, at, dur))
    return window(W, H, t, "chat.akdeniz.edu.tr — docker compose logs", "\n".join(body),
                  "Terminal log of a question passing through the Akdeniz University chat assistant: API, semantic cache miss, RabbitMQ queue, FastAPI, Qdrant search, vLLM, token streaming over Redis Streams; a second question with the same meaning is answered from the cache")


# ---------------------------------------------------------------- project cards

def card_vaultpane(t):
    dur = 7.0
    found = [("postgres", ":5432", "c"), ("redis", ":6379", "m"), ("rabbitmq", ":5672", "a"), ("mysql", ":3306", "c")]
    out = [out_line(0, 3.6, [("$ ", "d"), ("vaultpane scan", "t")], 0.2, dur)]
    for i, (n, p, c) in enumerate(found):
        out.append(out_line(0, 4.6 + i, [("  found ", "d"), (f"{n:<9}", c + " b"), (f"{p:<7}", "d"), ("ok", "g")], 0.9 + i * 0.7, dur))
    out.append(out_line(0, 8.6, [("  raw rows never leave the machine", "d")], 4.0, dur))
    return out


def card_transport(t):
    dur = 6.0
    out = [out_line(0, 3.6, [("$ ", "d"), ("bus track 34", "t")], 0.2, dur)]
    x, y = row(0, 5.2)
    stops, gap = 5, 8 * CW
    line = "".join("o" + ("-------" if s < stops - 1 else "") for s in range(stops))
    out.append(f'<text x="{x:.1f}" y="{y}" class="d">{line}</text>')
    out.append(
        f'<rect y="{y - SIZE + 3}" width="{CW * 1.4:.1f}" height="{SIZE - 2}" rx="2" fill="{t["amber"]}" x="{x:.1f}">'
        f'<animate attributeName="x" values="{x - 2:.1f};{x - 2:.1f};{x + (stops - 1) * gap - 2:.1f};{x + (stops - 1) * gap - 2:.1f}" keyTimes="0;0.1;0.85;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    out.append(out_line(0, 6.6, [("  haversine + bearing ", "d"), ("-> position", "c")], 0.2, dur))
    out.append(out_line(0, 7.6, [("  card tap ", "d"), ("-> rabbitmq -> ", "a"), ("paid", "g b")], 2.5, dur))
    return out


def card_traffic(t):
    dur = 6.0
    out = [out_line(0, 3.6, [("$ ", "d"), ("cvd --view protanopia", "t")], 0.2, dur)]
    x, y = row(0, 5.4)
    normal = ["#e5484d", "#f5a524", "#30a46c"]
    dalton = ["#ff5fa2", "#f5d524", "#2fa0d6"]
    out.append(f'<rect x="{x - 2:.1f}" y="{y - 18}" width="84" height="28" rx="14" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>')
    for i in range(3):
        on = [normal[i] if j == i * 2 else dalton[i] if j == i * 2 + 1 else t["border"] for j in range(6)]
        out.append(
            f'<circle cx="{x + 12 + i * 26:.1f}" cy="{y - 4}" r="8.5" fill="{t["border"]}"><animate attributeName="fill" values="{";".join(on)}" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/></circle>'
        )
    labels = ["red", "red, recoloured", "amber", "amber, recoloured", "green", "green, recoloured"]
    for j, lab in enumerate(labels):
        a, b = j * dur / 6, (j + 1) * dur / 6
        out.append(f'<text x="{x + 100:.1f}" y="{y}" class="{"d" if j % 2 == 0 else "a"}" opacity="0">{escape(lab)}{appear(a + 0.01, dur, b - 0.01)}</text>')
    out.append(out_line(0, 7, [("  YOLO finds the light;", "d")], 0.2, dur))
    out.append(out_line(0, 8, [("  colour + position pick the lamp", "d")], 0.2, dur))
    return out


def card_vefat(t):
    dur = 8.0
    out = [
        out_line(0, 3.6, [("$ ", "d"), ("crontab -l", "t")], 0.2, dur),
        out_line(0, 4.6, [("0 * * * *  ", "a"), ("python scrape.py", "t")], 0.6, dur),
    ]
    steps = [("  fetch list + detail pages", "d"), ("  skip notices already saved", "d"), ("  new ones -> supabase", "t"), ("  mail sent", "g b")]
    for i, (s, c) in enumerate(steps):
        out.append(out_line(0, 5.6 + i, [(s, c)], 1.6 + i * 0.8, dur))
    return out


PROJECTS = [
    ("vaultpane", "Vaultpane", "Finds the databases in Docker", "and shows what's inside.", "FastAPI · Docker · Redis", card_vaultpane),
    ("transport", "Public Transport", "Card payments, API gateway", "and live GPS in .NET 8.", ".NET 8 · CQRS · RabbitMQ", card_transport),
    ("traffic-cvd", "Traffic CVD", "Traffic lights, recoloured", "for colour-blind drivers.", "YOLO · OpenCV · Python", card_traffic),
    ("vefat-takip", "Vefat Takip", "Hourly scraper with email", "alerts, no duplicates.", "Python · BeautifulSoup", card_vefat),
]


def card(p, t):
    key, name, d1, d2, stack, fn = p
    W, H = 412, BAR + PAD * 2 + 10.2 * LH
    body = [
        f'<text x="{row(0, 0)[0]:.1f}" y="{row(0, 0)[1]}">{spans([("# ", "d"), (name, "g b")])}</text>',
        f'<text x="{row(0, 1)[0]:.1f}" y="{row(0, 1)[1]}">{spans([(d1, "t")])}</text>',
        f'<text x="{row(0, 2)[0]:.1f}" y="{row(0, 2)[1]}">{spans([(d2, "t")])}</text>',
        f'<text x="{row(0, 3)[0]:.1f}" y="{row(0, 3)[1]}" class="d">{escape(stack)}</text>',
    ]
    LINE_OFFSET[0] = 0.9
    body += fn(t)
    LINE_OFFSET[0] = 0.0
    return window(W, H, t, f"~/projects/{key}", "\n".join(body), f"{name}: {d1} {d2} Stack: {stack}")


# ---------------------------------------------------------------- stack.yaml

STACK = [
    ("backend", ["C#", ".NET 8", "Python", "FastAPI", "Flask"]),
    ("data", ["PostgreSQL", "Redis", "Qdrant", "pgvector", "RabbitMQ"]),
    ("ai", ["RAG", "vLLM", "semantic cache", "YOLO", "OpenCV"]),
    ("ops", ["Docker", "GitHub Actions", "Linux", "Next.js"]),
]


def stack(t):
    W = 840
    H = BAR + PAD * 2 + (len(STACK) + 1.6) * LH
    body = [typed(0, 0, PROMPT, "cat stack.yaml", 0.4, t)]
    at = 0.4 + 14 * 0.055 + 0.3
    for i, (k, items) in enumerate(STACK):
        parts = [(f"{k}:", "c b"), (" " * (9 - len(k)), "t"), ("[", "d")]
        for j, it in enumerate(items):
            parts.append((it, "t"))
            if j < len(items) - 1:
                parts.append((", ", "d"))
        parts.append(("]", "d"))
        body.append(out_line(0, i + 1.1, parts, at + i * 0.12))
    return window(W, H, t, "~/stack.yaml", "\n".join(body),
                  "Stack: C#, .NET 8, Python, FastAPI, Flask, PostgreSQL, Redis, Qdrant, pgvector, RabbitMQ, RAG, vLLM, YOLO, OpenCV, Docker, GitHub Actions, Linux, Next.js")


# ---------------------------------------------------------------- main

def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for mode, t in THEMES.items():
        (OUT / f"neofetch-{mode}.svg").write_text(header(t), encoding="utf-8")
        (OUT / f"logs-{mode}.svg").write_text(logs(t), encoding="utf-8")
        (OUT / f"stack-yaml-{mode}.svg").write_text(stack(t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"card-{p[0]}-{mode}.svg").write_text(card(p, t), encoding="utf-8")
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:28} {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
