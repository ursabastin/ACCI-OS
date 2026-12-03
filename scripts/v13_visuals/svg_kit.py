"""Shared Warm-Editorial SVG primitives for ACCI OS v1.3.0 technical diagrams.
Matches ACCI OS Warm Ground palette (#FAF8F3 linen, #2D4F38 moss, #B2542D clay, #B8860B ochre, #365369 slate).
"""
import html
import math

PAL = {
    "bg": "#FAF8F3",
    "rail": "#EFECE4",
    "card": "#FFFFFF",
    "border": "#DDD6C8",
    "border_strong": "#C4BAA7",
    "ink": "#1C1917",
    "ink2": "#44403C",
    "muted": "#78716C",
    "moss": "#2D4F38",
    "moss_bg": "#EBF2ED",
    "moss_bd": "#B9D4C1",
    "clay": "#B2542D",
    "clay_bg": "#FAEDE7",
    "clay_bd": "#ECC4B3",
    "ochre": "#9A6B16",
    "ochre_bg": "#FBF4E4",
    "ochre_bd": "#EAD6A4",
    "slate": "#365369",
    "slate_bg": "#EBF0F4",
    "slate_bd": "#BDD0DE",
    "brick": "#B83B33",
    "brick_bg": "#FBECEB",
}

FONT_SANS = "'Segoe UI', system-ui, -apple-system, sans-serif"
FONT_MONO = "'Cascadia Code', 'Consolas', 'Courier New', monospace"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def wrap_svg(fig_code: str, title: str, subtitle: str, body: str, w: int = 960, h: int = 560) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{PAL['ink2']}"/>
    </marker>
    <marker id="arr-moss" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{PAL['moss']}"/>
    </marker>
    <marker id="arr-clay" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{PAL['clay']}"/>
    </marker>
    <marker id="arr-slate" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{PAL['slate']}"/>
    </marker>
    <pattern id="dotgrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="#E3DDD0"/>
    </pattern>
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{PAL['bg']}"/>
  <rect x="14" y="14" width="{w-28}" height="{h-28}" rx="18" fill="{PAL['card']}" stroke="{PAL['border']}" stroke-width="1.5"/>
  <rect x="15" y="84" width="{w-30}" height="{h-100}" rx="0" fill="url(#dotgrid)" opacity="0.55"/>
  <!-- Editorial Header -->
  <rect x="15" y="15" width="{w-30}" height="68" rx="17" fill="{PAL['rail']}" opacity="0.65"/>
  <line x1="15" y1="83" x2="{w-15}" y2="83" stroke="{PAL['border']}" stroke-width="1.2"/>
  <rect x="32" y="31" width="96" height="26" rx="8" fill="{PAL['moss_bg']}" stroke="{PAL['moss_bd']}" stroke-width="1"/>
  <text x="80" y="48.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{PAL['moss']}">{esc(fig_code)}</text>
  <text x="142" y="45" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{PAL['ink']}">{esc(title)}</text>
  <text x="142" y="67" font-family="{FONT_SANS}" font-size="12.5" fill="{PAL['muted']}">{esc(subtitle)}</text>
  <!-- Body -->
  {body}
  <!-- Footer signature -->
  <text x="{w-32}" y="{h-24}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{PAL['muted']}">ACCI OS • FY BCA (Science) Sem I</text>
</svg>'''


def rect_box(x, y, w, h, title="", sub="", fill=None, stroke=None, title_color=None, rx=12, title_size=14, mono=False):
    fill = fill or PAL["card"]
    stroke = stroke or PAL["border_strong"]
    title_color = title_color or PAL["ink"]
    font = FONT_MONO if mono else FONT_SANS
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>']
    if title and sub:
        out.append(f'<text x="{x+w/2}" y="{y+h/2-5}" text-anchor="middle" font-family="{font}" font-size="{title_size}" font-weight="700" fill="{title_color}">{esc(title)}</text>')
        out.append(f'<text x="{x+w/2}" y="{y+h/2+15}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" fill="{PAL["muted"]}">{esc(sub)}</text>')
    elif title:
        lines = str(title).split("\n")
        start_y = y + h / 2 - (len(lines) - 1) * 8 + 5
        for idx, ln in enumerate(lines):
            out.append(f'<text x="{x+w/2}" y="{start_y + idx*17}" text-anchor="middle" font-family="{font}" font-size="{title_size}" font-weight="700" fill="{title_color}">{esc(ln)}</text>')
    return "\n  ".join(out)


def arrow(x1, y1, x2, y2, color=None, marker="arr", label="", label_dx=0, label_dy=-8, dashed=False, width=2):
    color = color or PAL["ink2"]
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{dash} marker-end="url(#{marker})"/>']
    if label:
        mx, my = (x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy
        out.append(f'<text x="{mx}" y="{my}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{color}">{esc(label)}</text>')
    return "\n  ".join(out)


def diamond(cx, cy, rx, ry, text, fill=None, stroke=None):
    fill = fill or PAL["ochre_bg"]
    stroke = stroke or PAL["ochre"]
    pts = f"{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}"
    lines = str(text).split("\n")
    ty = cy - (len(lines) - 1) * 7 + 4
    t_els = "".join(
        f'<text x="{cx}" y="{ty + i*15}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{PAL["ink"]}">{esc(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>{t_els}'


def oval(cx, cy, rx, ry, text, fill=None, stroke=None, color=None):
    fill = fill or PAL["moss_bg"]
    stroke = stroke or PAL["moss"]
    color = color or PAL["moss"]
    return (
        f'<rect x="{cx-rx}" y="{cy-ry}" width="{rx*2}" height="{ry*2}" rx="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
        f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{color}">{esc(text)}</text>'
    )


def parallelogram(cx, cy, w, h, text, fill=None, stroke=None):
    fill = fill or PAL["slate_bg"]
    stroke = stroke or PAL["slate"]
    skew = 16
    x, y = cx - w / 2, cy - h / 2
    pts = f"{x+skew},{y} {x+w+skew},{y} {x+w-skew},{y+h} {x-skew},{y+h}"
    return (
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
        f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{PAL["slate"]}">{esc(text)}</text>'
    )


def graph_node(cx, cy, label, r=23, fill=None, stroke=None, text_color=None, badge=""):
    fill = fill or PAL["card"]
    stroke = stroke or PAL["moss"]
    text_color = text_color or PAL["ink"]
    out = [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.3"/>',
        f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{text_color}">{esc(label)}</text>',
    ]
    if badge:
        out.append(f'<rect x="{cx-26}" y="{cy-r-24}" width="52" height="19" rx="6" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
        out.append(f'<text x="{cx}" y="{cy-r-11}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{PAL["ochre"]}">{esc(badge)}</text>')
    return "\n  ".join(out)


def graph_edge(x1, y1, x2, y2, weight="", color=None, width=2.2, directed=False, r=23, dashed=False, label_offset=12):
    color = color or PAL["ink2"]
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy) or 1
    ux, uy = dx / dist, dy / dist
    sx, sy = x1 + ux * r, y1 + uy * r
    ex, ey = x2 - ux * (r + (4 if directed else 0)), y2 - uy * (r + (4 if directed else 0))
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    mk = ' marker-end="url(#arr)"' if directed else ""
    if directed and color == PAL["moss"]:
        mk = ' marker-end="url(#arr-moss)"'
    elif directed and color == PAL["clay"]:
        mk = ' marker-end="url(#arr-clay)"'
    out = [f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" stroke-width="{width}"{dash}{mk}/>']
    if weight != "":
        mx, my = (sx + ex) / 2, (sy + ey) / 2
        nx, ny = -uy * label_offset, ux * label_offset
        out.append(f'<rect x="{mx+nx-14:.1f}" y="{my+ny-10:.1f}" width="28" height="19" rx="6" fill="{PAL["card"]}" stroke="{PAL["border"]}"/>')
        out.append(f'<text x="{mx+nx:.1f}" y="{my+ny+3.5:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{color}">{esc(weight)}</text>')
    return "\n  ".join(out)


def logic_gate(kind: str, x: float, y: float, scale: float = 1.0, label: str = ""):
    """Draws authentic IEEE logic gate symbol anchored at (x, y) top-left of ~70x44 box."""
    s = scale
    out = [f'<g transform="translate({x},{y}) scale({s})">']
    fill = PAL["card"]
    st = PAL["ink"]
    if kind in ("AND", "NAND"):
        out.append(f'<path d="M 10,4 L 38,4 A 20,20 0 0,1 38,44 L 10,44 Z" fill="{fill}" stroke="{st}" stroke-width="2.2"/>')
        out.append(f'<line x1="0" y1="14" x2="10" y2="14" stroke="{st}" stroke-width="2"/>')
        out.append(f'<line x1="0" y1="34" x2="10" y2="34" stroke="{st}" stroke-width="2"/>')
        if kind == "NAND":
            out.append(f'<circle cx="63" cy="24" r="5" fill="{fill}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
            out.append(f'<line x1="68" y1="24" x2="78" y2="24" stroke="{st}" stroke-width="2"/>')
        else:
            out.append(f'<line x1="58" y1="24" x2="74" y2="24" stroke="{st}" stroke-width="2"/>')
    elif kind in ("OR", "NOR", "XOR", "XNOR"):
        if kind in ("XOR", "XNOR"):
            out.append(f'<path d="M 4,4 Q 16,24 4,44" fill="none" stroke="{PAL["moss"]}" stroke-width="2.2"/>')
        out.append(f'<path d="M 10,4 Q 22,24 10,44 L 32,44 Q 52,44 62,24 Q 52,4 32,4 Z" fill="{fill}" stroke="{st}" stroke-width="2.2"/>')
        out.append(f'<line x1="0" y1="14" x2="14" y2="14" stroke="{st}" stroke-width="2"/>')
        out.append(f'<line x1="0" y1="34" x2="14" y2="34" stroke="{st}" stroke-width="2"/>')
        if kind in ("NOR", "XNOR"):
            out.append(f'<circle cx="67" cy="24" r="5" fill="{fill}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
            out.append(f'<line x1="72" y1="24" x2="82" y2="24" stroke="{st}" stroke-width="2"/>')
        else:
            out.append(f'<line x1="62" y1="24" x2="76" y2="24" stroke="{st}" stroke-width="2"/>')
    elif kind == "NOT":
        out.append(f'<polygon points="10,6 52,24 10,42" fill="{fill}" stroke="{st}" stroke-width="2.2"/>')
        out.append(f'<line x1="0" y1="24" x2="10" y2="24" stroke="{st}" stroke-width="2"/>')
        out.append(f'<circle cx="57" cy="24" r="5" fill="{fill}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
        out.append(f'<line x1="62" y1="24" x2="74" y2="24" stroke="{st}" stroke-width="2"/>')
    if label:
        out.append(f'<text x="34" y="60" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{PAL["moss"]}">{esc(label)}</text>')
    out.append("</g>")
    return "\n  ".join(out)


def dip_ic(x: float, y: float, w: float, h: float, title: str, left_pins: list, right_pins: list):
    """Draws an authentic DIP IC chip with top U-notch and left/right pin arrays."""
    n = len(left_pins)
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#292524" stroke="#1C1917" stroke-width="2"/>',
        f'<path d="M {x+w/2-14},{y} A 14,14 0 0,0 {x+w/2+14},{y}" fill="{PAL["bg"]}" stroke="#57534E" stroke-width="1.5"/>',
        f'<circle cx="{x+18}" cy="{y+22}" r="4.5" fill="#A8A29E"/>',
        f'<text x="{x+w/2}" y="{y+h/2+4}" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="#FAF8F3">{esc(title)}</text>',
    ]
    step = (h - 32) / max(1, n - 1) if n > 1 else 0
    for i in range(n):
        py = y + 16 + i * step
        lnum, ltxt = left_pins[i]
        rnum, rtxt = right_pins[i]
        # Left pin
        out.append(f'<rect x="{x-14}" y="{py-5}" width="14" height="10" rx="2" fill="#D6D3D1" stroke="#78716C"/>')
        out.append(f'<text x="{x+8}" y="{py+4}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#E7E5E4">{lnum}</text>')
        lcol = PAL["clay"] if "GND" in ltxt else (PAL["moss"] if "VCC" in ltxt else PAL["ink"])
        out.append(f'<text x="{x-20}" y="{py+4}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{lcol}">{esc(ltxt)}</text>')
        # Right pin
        out.append(f'<rect x="{x+w}" y="{py-5}" width="14" height="10" rx="2" fill="#D6D3D1" stroke="#78716C"/>')
        out.append(f'<text x="{x+w-8}" y="{py+4}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="#E7E5E4">{rnum}</text>')
        rcol = PAL["clay"] if "GND" in rtxt else (PAL["moss"] if "VCC" in rtxt else PAL["ink"])
        out.append(f'<text x="{x+w+20}" y="{py+4}" text-anchor="start" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{rcol}">{esc(rtxt)}</text>')
    return "\n  ".join(out)


def table_svg(x, y, col_widths, headers, rows, row_h=30, header_fill=None):
    header_fill = header_fill or PAL["moss_bg"]
    total_w = sum(col_widths)
    total_h = row_h * (len(rows) + 1)
    out = [f'<rect x="{x}" y="{y}" width="{total_w}" height="{total_h}" rx="10" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>']
    out.append(f'<rect x="{x}" y="{y}" width="{total_w}" height="{row_h}" rx="10" fill="{header_fill}"/>')
    out.append(f'<line x1="{x}" y1="{y+row_h}" x2="{x+total_w}" y2="{y+row_h}" stroke="{PAL["border_strong"]}" stroke-width="1.2"/>')
    cx = x
    for idx, (hd, cw) in enumerate(zip(headers, col_widths)):
        if idx > 0:
            out.append(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y+total_h}" stroke="{PAL["border"]}" stroke-width="1"/>')
        out.append(f'<text x="{cx+cw/2}" y="{y+row_h/2+4.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{PAL["moss"]}">{esc(hd)}</text>')
        cx += cw
    for r_i, row in enumerate(rows):
        ry = y + row_h * (r_i + 1)
        if r_i > 0:
            out.append(f'<line x1="{x}" y1="{ry}" x2="{x+total_w}" y2="{ry}" stroke="{PAL["border"]}" stroke-width="0.9"/>')
        cx = x
        for c_i, (cell, cw) in enumerate(zip(row, col_widths)):
            out.append(f'<text x="{cx+cw/2}" y="{ry+row_h/2+4.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{PAL["ink"]}">{esc(cell)}</text>')
            cx += cw
    return "\n  ".join(out)
