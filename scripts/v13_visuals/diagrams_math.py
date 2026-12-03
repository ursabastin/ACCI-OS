"""24 Warm-Editorial SVG diagrams for MTH-115-T: Graph Theory & Neo4j (FY BCA Science Sem I).

Units:
  - sub-math-u1 (MTH-1.1 .. MTH-1.9): Graph Fundamentals, Degrees, Special Graphs & Matrices
  - sub-math-u2 (MTH-2.1 .. MTH-2.7): Isomorphism, Walks/Connectivity, Euler/Hamilton & Trees
  - sub-math-u3 (MTH-3.1 .. MTH-3.5): BFS/DFS, Kruskal/Prim MST & Dijkstra Shortest Path
  - sub-math-u4 (MTH-4.1 .. MTH-4.3): Graph Databases, RDBMS vs Neo4j & Cypher (CQL)
"""
import math
from .svg_kit import (
    PAL,
    FONT_SANS,
    FONT_MONO,
    esc,
    wrap_svg,
    rect_box,
    arrow,
    graph_node,
    graph_edge,
    table_svg,
)


# ---------------------------------------------------------------------------
# Local Warm-Editorial Helpers
# ---------------------------------------------------------------------------

def _meta(
    did: str,
    unit_id: str,
    fig_code: str,
    title: str,
    caption: str,
    tags: list[str],
    svg: str,
) -> dict:
    return {
        "id": did,
        "subjectId": "sub-math",
        "unitId": unit_id,
        "figCode": fig_code,
        "title": title,
        "caption": caption,
        "sourceType": "diagram",
        "license": "ACCI OS Original",
        "attribution": "ACCI OS Diagram Studio",
        "tags": tags,
        "svg": svg,
    }


def _card(x, y, w, h, title="", accent="moss", fill=None, rx=12):
    bg_map = {
        "moss": (PAL["moss_bg"], PAL["moss_bd"], PAL["moss"]),
        "clay": (PAL["clay_bg"], PAL["clay_bd"], PAL["clay"]),
        "ochre": (PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"]),
        "slate": (PAL["slate_bg"], PAL["slate_bd"], PAL["slate"]),
        "brick": (PAL["brick_bg"], "#E4B4B1", PAL["brick"]),
        "rail": (PAL["rail"], PAL["border_strong"], PAL["ink2"]),
    }
    hbg, bd, ink = bg_map.get(accent, bg_map["moss"])
    body_fill = fill or PAL["card"]
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{body_fill}" stroke="{bd}" stroke-width="1.5"/>'
    ]
    if title:
        out.append(
            f'<path d="M {x+rx},{y} H {x+w-rx} Q {x+w},{y} {x+w},{y+rx} V {y+30} H {x} V {y+rx} Q {x},{y} {x+rx},{y} Z" fill="{hbg}"/>'
        )
        out.append(f'<line x1="{x}" y1="{y+30}" x2="{x+w}" y2="{y+30}" stroke="{bd}" stroke-width="1.1"/>')
        out.append(
            f'<text x="{x+14}" y="{y+20}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{ink}">{esc(title)}</text>'
        )
    return "\n  ".join(out)


def _pill(cx, cy, text, bg=None, bd=None, color=None, w=None, h=22, font_size=11, mono=True):
    bg = bg or PAL["moss_bg"]
    bd = bd or PAL["moss_bd"]
    color = color or PAL["moss"]
    tw = w or max(44, int(len(str(text)) * (font_size * 0.68) + 18))
    font = FONT_MONO if mono else FONT_SANS
    return (
        f'<rect x="{cx - tw/2:.1f}" y="{cy - h/2:.1f}" width="{tw:.1f}" height="{h}" rx="{h/2:.1f}" '
        f'fill="{bg}" stroke="{bd}" stroke-width="1.1"/>'
        f'<text x="{cx:.1f}" y="{cy + font_size*0.35:.1f}" text-anchor="middle" '
        f'font-family="{font}" font-size="{font_size}" font-weight="700" fill="{color}">{esc(text)}</text>'
    )


def _curved_edge(
    x1, y1, x2, y2, bend=28, color=None, width=2.2, label="",
    directed=False, r=20, dashed=False, label_t=0.5, label_dy=0
):
    color = color or PAL["ink2"]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy) or 1
    nx, ny = -dy / dist, dx / dist
    cpx, cpy = mx + nx * bend, my + ny * bend

    # Trim endpoints near circles along tangent toward control point
    sdx, sdy = cpx - x1, cpy - y1
    sd = math.hypot(sdx, sdy) or 1
    sx, sy = x1 + sdx / sd * r, y1 + sdy / sd * r

    edx, edy = cpx - x2, cpy - y2
    ed = math.hypot(edx, edy) or 1
    end_r = r + (4 if directed else 0)
    ex, ey = x2 + edx / ed * end_r, y2 + edy / ed * end_r

    dash = ' stroke-dasharray="6,4"' if dashed else ""
    mk = ""
    if directed:
        if color == PAL["moss"]:
            mk = ' marker-end="url(#arr-moss)"'
        elif color == PAL["clay"]:
            mk = ' marker-end="url(#arr-clay)"'
        elif color == PAL["slate"]:
            mk = ' marker-end="url(#arr-slate)"'
        else:
            mk = ' marker-end="url(#arr)"'

    out = [
        f'<path d="M {sx:.1f},{sy:.1f} Q {cpx:.1f},{cpy:.1f} {ex:.1f},{ey:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{width}"{dash}{mk}/>'
    ]
    if label:
        t = label_t
        lx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * cpx + t ** 2 * ex
        ly = (1 - t) ** 2 * sy + 2 * (1 - t) * t * cpy + t ** 2 * ey + label_dy
        bw = max(26, len(str(label)) * 7 + 12)
        out.append(
            f'<rect x="{lx - bw/2:.1f}" y="{ly - 9.5:.1f}" width="{bw:.1f}" height="19" rx="6" '
            f'fill="{PAL["card"]}" stroke="{PAL["border"]}"/>'
        )
        out.append(
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{color}">{esc(label)}</text>'
        )
    return "\n  ".join(out)


def _self_loop(cx, cy, r=20, angle_deg=-90, color=None, label="", directed=False):
    color = color or PAL["clay"]
    rad = math.radians(angle_deg)
    a1 = rad - 0.55
    a2 = rad + 0.55
    sx, sy = cx + math.cos(a1) * r, cy + math.sin(a1) * r
    ex, ey = cx + math.cos(a2) * (r + (3 if directed else 0)), cy + math.sin(a2) * (r + (3 if directed else 0))
    c1x, c1y = cx + math.cos(a1 - 0.25) * (r + 44), cy + math.sin(a1 - 0.25) * (r + 44)
    c2x, c2y = cx + math.cos(a2 + 0.25) * (r + 44), cy + math.sin(a2 + 0.25) * (r + 44)
    mk = ' marker-end="url(#arr-clay)"' if directed else ""
    out = [
        f'<path d="M {sx:.1f},{sy:.1f} C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {ex:.1f},{ey:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="2.2"{mk}/>'
    ]
    if label:
        lx = cx + math.cos(rad) * (r + 43)
        ly = cy + math.sin(rad) * (r + 43)
        out.append(
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{color}">{esc(label)}</text>'
        )
    return "\n  ".join(out)


def _colored_table(
    x, y, col_widths, headers, rows, row_h=28,
    header_fill=None, header_ink=None, row_fills=None, row_inks=None, font_size=11
):
    header_fill = header_fill or PAL["moss_bg"]
    header_ink = header_ink or PAL["moss"]
    total_w = sum(col_widths)
    total_h = row_h * (len(rows) + 1)
    out = [
        f'<rect x="{x}" y="{y}" width="{total_w}" height="{total_h}" rx="10" '
        f'fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>',
        f'<path d="M {x+10},{y} H {x+total_w-10} Q {x+total_w},{y} {x+total_w},{y+10} V {y+row_h} H {x} V {y+10} Q {x},{y} {x+10},{y} Z" fill="{header_fill}"/>',
    ]
    for r_i, _ in enumerate(rows):
        ry = y + row_h * (r_i + 1)
        rf = row_fills[r_i] if row_fills and r_i < len(row_fills) else None
        if rf:
            if r_i == len(rows) - 1:
                out.append(
                    f'<path d="M {x},{ry} H {x+total_w} V {ry+row_h-10} Q {x+total_w},{ry+row_h} {x+total_w-10},{ry+row_h} '
                    f'H {x+10} Q {x},{ry+row_h} {x},{ry+row_h-10} Z" fill="{rf}"/>'
                )
            else:
                out.append(f'<rect x="{x+0.8}" y="{ry}" width="{total_w-1.6}" height="{row_h}" fill="{rf}"/>')
    out.append(f'<line x1="{x}" y1="{y+row_h}" x2="{x+total_w}" y2="{y+row_h}" stroke="{PAL["border_strong"]}" stroke-width="1.2"/>')
    cx = x
    for idx, (hd, cw) in enumerate(zip(headers, col_widths)):
        if idx > 0:
            out.append(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y+total_h}" stroke="{PAL["border"]}" stroke-width="0.9"/>')
        out.append(
            f'<text x="{cx+cw/2}" y="{y+row_h/2+4}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="{font_size}" font-weight="700" fill="{header_ink}">{esc(hd)}</text>'
        )
        cx += cw
    for r_i, row in enumerate(rows):
        ry = y + row_h * (r_i + 1)
        if r_i > 0:
            out.append(f'<line x1="{x}" y1="{ry}" x2="{x+total_w}" y2="{ry}" stroke="{PAL["border"]}" stroke-width="0.9"/>')
        r_ink = row_inks[r_i] if row_inks and r_i < len(row_inks) else PAL["ink"]
        cx = x
        for c_i, (cell, cw) in enumerate(zip(row, col_widths)):
            fw = "700" if (c_i == 0 or r_ink != PAL["ink"]) else "400"
            out.append(
                f'<text x="{cx+cw/2}" y="{ry+row_h/2+4}" text-anchor="middle" '
                f'font-family="{FONT_MONO}" font-size="{font_size}" font-weight="{fw}" fill="{r_ink}">{esc(cell)}</text>'
            )
            cx += cw
    return "\n  ".join(out)


def _node(cx, cy, label, r=19, fill=None, stroke=None, text_color=None, font_size=13):
    fill = fill or PAL["card"]
    stroke = stroke or PAL["moss"]
    text_color = text_color or PAL["ink"]
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
        f'<text x="{cx}" y="{cy + font_size*0.36:.1f}" text-anchor="middle" '
        f'font-family="{FONT_MONO}" font-size="{font_size}" font-weight="700" fill="{text_color}">{esc(label)}</text>'
    )


def _text(x, y, txt, size=12, color=None, weight="400", anchor="start", mono=False):
    color = color or PAL["ink"]
    font = FONT_MONO if mono else FONT_SANS
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}">{esc(txt)}</text>'


# ===========================================================================
# UNIT 1 DIAGRAMS (MTH-1.1 .. MTH-1.9)
# ===========================================================================

def _d01_unit1_map() -> dict:
    parts = [
        # Top banner
        rect_box(270, 102, 420, 48, "UNIT 1: GRAPH FUNDAMENTALS & MATRICES", "MTH-115-T • Discrete Structures Foundation", PAL["moss_bg"], PAL["moss"], PAL["moss"], rx=12, title_size=14),
        # 4 main progression pillars
        _card(36, 188, 204, 210, "1. Core Terminology", "moss"),
        _text(50, 240, "• Graph G = (V, E)", 12, PAL["ink"], "700", mono=True),
        _text(50, 264, "• Vertices & Edges", 11.5, PAL["ink2"]),
        _text(50, 286, "• Self-loops & Parallel", 11.5, PAL["ink2"]),
        _text(50, 308, "• Simple vs Multigraph", 11.5, PAL["ink2"]),
        _text(50, 330, "• Pseudograph & Digraph", 11.5, PAL["ink2"]),
        _text(50, 352, "• Subgraphs & G̅", 11.5, PAL["ink2"]),
        _pill(138, 378, "|V| = n, |E| = m", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=156),

        _card(262, 188, 204, 210, "2. Degrees & Lemmas", "clay"),
        _text(276, 240, "• ∑ deg(v) = 2|E|", 12, PAL["clay"], "700", mono=True),
        _text(276, 264, "• Even # odd vertices", 11.5, PAL["ink2"]),
        _text(276, 286, "• Pendant (deg = 1)", 11.5, PAL["ink2"]),
        _text(276, 308, "• Isolated (deg = 0)", 11.5, PAL["ink2"]),
        _text(276, 330, "• Digraph: ∑d⁻ = ∑d⁺", 11.5, PAL["ink2"]),
        _text(276, 352, "• Havel-Hakimi Test", 11.5, PAL["ink2"]),
        _pill(364, 378, "Graphic Sequence", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=156),

        _card(488, 188, 204, 210, "3. Special Families", "ochre"),
        _text(502, 240, "• Complete Kₙ: n(n-1)/2", 11.5, PAL["ochre"], "700", mono=True),
        _text(502, 264, "• Cycle Cₙ & Wheel Wₙ", 11.5, PAL["ink2"]),
        _text(502, 286, "• Regular (k-regular)", 11.5, PAL["ink2"]),
        _text(502, 308, "• Hypercube Qₙ (2ⁿ)", 11.5, PAL["ink2"]),
        _text(502, 330, "• Bipartite Kₘ,ₙ", 11.5, PAL["ink2"]),
        _text(502, 352, "• 2-Coloring (no odd C)", 11.5, PAL["ink2"]),
        _pill(590, 378, "χ(G) ≤ 2 ⇔ Bipartite", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=164),

        _card(714, 188, 210, 210, "4. Matrix Models", "slate"),
        _text(728, 240, "• Adjacency A (n × n)", 11.5, PAL["slate"], "700", mono=True),
        _text(728, 264, "• Symmetric if simple", 11.5, PAL["ink2"]),
        _text(728, 286, "• Row sum = deg(vᵢ)", 11.5, PAL["ink2"]),
        _text(728, 308, "• Incidence M (n × m)", 11.5, PAL["ink2"]),
        _text(728, 330, "• Col sum = 2 (each e)", 11.5, PAL["ink2"]),
        _text(728, 352, "• Adjacency List O(V+E)", 11.5, PAL["ink2"]),
        _pill(819, 378, "Aᵏ counts k-walks", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=162),

        # Branch arrows from top banner
        arrow(350, 150, 138, 186, PAL["moss"], "arr-moss", width=1.8),
        arrow(430, 150, 364, 186, PAL["clay"], "arr-clay", width=1.8),
        arrow(530, 150, 590, 186, PAL["ochre"], "arr", width=1.8),
        arrow(610, 150, 819, 186, PAL["slate"], "arr-slate", width=1.8),
        # Horizontal flow connectors
        arrow(240, 293, 260, 293, PAL["ink2"], "arr", width=1.8),
        arrow(466, 293, 486, 293, PAL["ink2"], "arr", width=1.8),
        arrow(692, 293, 712, 293, PAL["ink2"], "arr", width=1.8),

        # Bottom synthesis formula bar
        _card(36, 420, 888, 94, "Unit 1 Exam Formula Sheet", "rail"),
        _pill(160, 478, "∑ deg(v) = 2|E|", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=196, h=28, font_size=12),
        _pill(386, 478, "|E(Kₙ)| = n(n-1)/2", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=206, h=28, font_size=12),
        _pill(614, 478, "|E(G)|+|E(G̅)| = n(n-1)/2", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=214, h=28, font_size=11.5),
        _pill(824, 478, "A = Aᵀ (undirected)", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=170, h=28, font_size=11.5),
    ]
    svg = wrap_svg(
        "MTH-1.1",
        "Unit 1 Concept Map: Graph Theory Foundations",
        "Progression from vertex-edge anatomy to handshaking, special graph families, and matrix encodings",
        "\n  ".join(parts),
    )
    return _meta(
        "math-unit1-map",
        "sub-math-u1",
        "MTH-1.1",
        "Unit 1 Concept Map: Graph Theory Foundations",
        "Overview of Unit 1 linking graph terminology, degree theorems, special families, and matrix representations.",
        ["unit1", "concept-map", "terminology", "handshaking", "matrices"],
        svg,
    )


def _d02_graph_anatomy() -> dict:
    # Left panel: Undirected pseudograph showing all anatomy elements
    # Vertices: v1(170,210), v2(340,210), v3(255,345), v4(440,345) pendant, v5(500,210) isolated
    parts = [
        _card(32, 98, 560, 414, "Undirected Graph Anatomy (G = (V, E))", "moss"),
        # Parallel edges between v1 and v2
        _curved_edge(155, 225, 330, 225, bend=-36, color=PAL["slate"], width=2.4, label="e₁", r=21),
        _curved_edge(155, 225, 330, 225, bend=36, color=PAL["slate"], width=2.4, label="e₂", r=21),
        # Self-loop at v1
        _self_loop(155, 225, r=21, angle_deg=-135, color=PAL["clay"], label="e₃ (loop)"),
        # Simple edges
        graph_edge(155, 225, 245, 360, "e₄", PAL["ink2"], 2.2, False, 21, label_offset=-16),
        graph_edge(330, 225, 245, 360, "e₅", PAL["ink2"], 2.2, False, 21, label_offset=16),
        # Pendant edge v3 -> v4
        graph_edge(245, 360, 415, 360, "e₆", PAL["moss"], 2.5, False, 21, label_offset=-15),
        # Nodes
        _node(155, 225, "v₁", 21, PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        _node(330, 225, "v₂", 21, PAL["card"], PAL["moss"], PAL["ink"]),
        _node(245, 360, "v₃", 21, PAL["card"], PAL["moss"], PAL["ink"]),
        _node(415, 360, "v₄", 21, PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        _node(510, 225, "v₅", 21, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"]),
        # Callout badges
        _pill(242, 152, "Parallel (Multiple) Edges", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=182, h=22, font_size=10.5),
        _pill(110, 305, "Self-loop (+2 deg)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=134, h=22, font_size=10.5),
        _pill(415, 405, "Pendant: deg(v₄)=1", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=146, h=22, font_size=10.5),
        _pill(510, 270, "Isolated: deg(v₅)=0", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=144, h=22, font_size=10.5),
        # Degree summary strip inside left card
        rect_box(50, 442, 524, 54, "Degree Check: deg(v₁)=5, deg(v₂)=3, deg(v₃)=3, deg(v₄)=1, deg(v₅)=0", "Sum = 5 + 3 + 3 + 1 + 0 = 12 = 2 × 6 edges (loop e₃ adds +2)", PAL["rail"], PAL["border_strong"], PAL["ink"], rx=10, title_size=12, mono=True),

        # Right panel: Directed Graph (Digraph)
        _card(612, 98, 316, 414, "Digraph: In-Degree & Out-Degree", "slate"),
        # Directed edges among a(710,210), b(845,210), c(775,335)
        _curved_edge(700, 215, 845, 215, bend=-26, color=PAL["moss"], width=2.3, label="", directed=True, r=21),
        _curved_edge(845, 215, 700, 215, bend=-26, color=PAL["clay"], width=2.3, label="", directed=True, r=21),
        graph_edge(700, 215, 772, 335, "", PAL["slate"], 2.3, True, 21),
        graph_edge(845, 215, 772, 335, "", PAL["slate"], 2.3, True, 21),
        _node(700, 215, "u", 21, PAL["slate_bg"], PAL["slate"], PAL["slate"]),
        _node(845, 215, "v", 21, PAL["slate_bg"], PAL["slate"], PAL["slate"]),
        _node(772, 335, "w", 21, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"]),
        _text(772, 165, "Directed arc (u → v)", 11, PAL["moss"], "700", "middle", mono=True),
        _text(772, 260, "Antiparallel (v → u)", 10.5, PAL["clay"], "700", "middle", mono=True),
        # Digraph degree table
        _colored_table(
            632, 378, [58, 74, 74, 70],
            ["Node", "deg⁻(in)", "deg⁺(out)", "Role"],
            [
                ["u", "1", "2", "Mixed"],
                ["v", "1", "2", "Mixed"],
                ["w", "2", "0", "Sink"],
            ],
            row_h=26, header_fill=PAL["slate_bg"], header_ink=PAL["slate"], font_size=11,
        ),
        _text(770, 501, "∑ deg⁻(v) = ∑ deg⁺(v) = |E| = 4", 11.5, PAL["slate"], "700", "middle", mono=True),
    ]
    svg = wrap_svg(
        "MTH-1.2",
        "Graph Anatomy: Vertices, Edges, Loops & Digraph Degrees",
        "Core structural elements in undirected pseudographs and directed graphs (digraphs)",
        "\n  ".join(parts),
    )
    return _meta(
        "math-graph-anatomy",
        "sub-math-u1",
        "MTH-1.2",
        "Graph Anatomy: Vertices, Edges, Loops & Digraph Degrees",
        "Labeled diagram showing simple edges, parallel edges, self-loops (+2 degree), pendant and isolated vertices, plus digraph in-degree and out-degree.",
        ["anatomy", "vertices", "edges", "self-loop", "pendant", "isolated", "digraph"],
        svg,
    )


def _d03_graph_taxonomy() -> dict:
    # 2x2 grid of cards
    def mini_nodes(pts, col):
        return "\n  ".join(_node(x, y, lb, 16, PAL["card"], col, PAL["ink"], 12) for x, y, lb in pts)

    parts = [
        # Card 1: Simple Graph (top-left)
        _card(34, 98, 434, 198, "1. Simple Graph", "moss"),
        graph_edge(92, 168, 212, 168, "", PAL["moss"], 2.2, False, 16),
        graph_edge(92, 168, 152, 246, "", PAL["moss"], 2.2, False, 16),
        graph_edge(212, 168, 152, 246, "", PAL["moss"], 2.2, False, 16),
        mini_nodes([(92, 168, "A"), (212, 168, "B"), (152, 246, "C")], PAL["moss"]),
        _text(255, 162, "Edges:", 12, PAL["muted"], "700"),
        _text(308, 162, "Undirected", 12, PAL["ink"], "700"),
        _text(255, 188, "Multiple edges:", 12, PAL["muted"], "700"),
        _text(364, 188, "NO", 12, PAL["brick"], "700", mono=True),
        _text(255, 214, "Self-loops:", 12, PAL["muted"], "700"),
        _text(364, 214, "NO", 12, PAL["brick"], "700", mono=True),
        _pill(352, 256, "Use: Social friendships", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=194, font_size=10.5, mono=False),

        # Card 2: Multigraph (top-right)
        _card(492, 98, 434, 198, "2. Multigraph", "slate"),
        _curved_edge(550, 174, 670, 174, bend=-24, color=PAL["slate"], width=2.2, r=16),
        _curved_edge(550, 174, 670, 174, bend=24, color=PAL["slate"], width=2.2, r=16),
        graph_edge(550, 174, 610, 248, "", PAL["slate"], 2.2, False, 16),
        graph_edge(670, 174, 610, 248, "", PAL["slate"], 2.2, False, 16),
        mini_nodes([(550, 174, "A"), (670, 174, "B"), (610, 248, "C")], PAL["slate"]),
        _text(712, 162, "Edges:", 12, PAL["muted"], "700"),
        _text(765, 162, "Undirected", 12, PAL["ink"], "700"),
        _text(712, 188, "Multiple edges:", 12, PAL["muted"], "700"),
        _text(822, 188, "YES", 12, PAL["moss"], "700", mono=True),
        _text(712, 214, "Self-loops:", 12, PAL["muted"], "700"),
        _text(822, 214, "NO", 12, PAL["brick"], "700", mono=True),
        _pill(810, 256, "Use: Redundant fiber links", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=198, font_size=10.5, mono=False),

        # Card 3: Pseudograph (bottom-left)
        _card(34, 314, 434, 200, "3. Pseudograph", "clay"),
        _self_loop(96, 396, r=16, angle_deg=-130, color=PAL["clay"]),
        _curved_edge(96, 396, 212, 396, bend=-22, color=PAL["clay"], width=2.2, r=16),
        _curved_edge(96, 396, 212, 396, bend=22, color=PAL["clay"], width=2.2, r=16),
        graph_edge(96, 396, 154, 470, "", PAL["clay"], 2.2, False, 16),
        graph_edge(212, 396, 154, 470, "", PAL["clay"], 2.2, False, 16),
        mini_nodes([(96, 396, "A"), (212, 396, "B"), (154, 470, "C")], PAL["clay"]),
        _text(255, 380, "Edges:", 12, PAL["muted"], "700"),
        _text(308, 380, "Undirected", 12, PAL["ink"], "700"),
        _text(255, 406, "Multiple edges:", 12, PAL["muted"], "700"),
        _text(364, 406, "YES", 12, PAL["moss"], "700", mono=True),
        _text(255, 432, "Self-loops:", 12, PAL["muted"], "700"),
        _text(364, 432, "YES", 12, PAL["moss"], "700", mono=True),
        _pill(352, 474, "Use: Diagnostic loopback", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=194, font_size=10.5, mono=False),

        # Card 4: Simple Digraph (bottom-right)
        _card(492, 314, 434, 200, "4. Simple Directed Graph (Digraph)", "ochre"),
        _curved_edge(550, 392, 670, 392, bend=-20, color=PAL["ochre"], width=2.2, directed=True, r=16),
        _curved_edge(670, 392, 550, 392, bend=-20, color=PAL["clay"], width=2.2, directed=True, r=16),
        graph_edge(550, 392, 610, 470, "", PAL["ochre"], 2.2, True, 16),
        graph_edge(610, 470, 670, 392, "", PAL["ochre"], 2.2, True, 16),
        mini_nodes([(550, 392, "A"), (670, 392, "B"), (610, 470, "C")], PAL["ochre"]),
        _text(712, 380, "Edges:", 12, PAL["muted"], "700"),
        _text(765, 380, "Directed (u → v)", 12, PAL["ink"], "700"),
        _text(712, 406, "Parallel same-dir:", 12, PAL["muted"], "700"),
        _text(840, 406, "NO", 12, PAL["brick"], "700", mono=True),
        _text(712, 432, "Antiparallel pair:", 12, PAL["muted"], "700"),
        _text(840, 432, "YES", 12, PAL["moss"], "700", mono=True),
        _pill(810, 474, "Use: Web links & Followers", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=198, font_size=10.5, mono=False),
    ]
    svg = wrap_svg(
        "MTH-1.3",
        "Graph Taxonomy: Simple, Multigraph, Pseudograph & Digraph",
        "Side-by-side structural comparison of edge direction, parallel edges, and self-loops",
        "\n  ".join(parts),
    )
    return _meta(
        "math-graph-taxonomy",
        "sub-math-u1",
        "MTH-1.3",
        "Graph Taxonomy: Simple, Multigraph, Pseudograph & Digraph",
        "Four-card taxonomy comparing Simple Graphs, Multigraphs, Pseudographs, and Simple Digraphs with concrete mini-graphs and real-world use cases.",
        ["taxonomy", "simple-graph", "multigraph", "pseudograph", "digraph"],
        svg,
    )


def _d04_handshaking_proof() -> dict:
    # 5-vertex, 6-edge graph: v1(deg 3, odd), v2(deg 3, odd), v3(deg 3, odd), v4(deg 2, even), v5(deg 1, odd)
    # Edges: (v1,v2), (v1,v3), (v1,v4), (v2,v3), (v2,v4), (v3,v5)
    pts = {
        "v1": (125, 195),
        "v2": (290, 195),
        "v3": (208, 325),
        "v4": (208, 128),
        "v5": (372, 325),
    }
    edges = [("v1", "v2", "e₁"), ("v1", "v3", "e₂"), ("v1", "v4", "e₃"), ("v2", "v3", "e₄"), ("v2", "v4", "e₅"), ("v3", "v5", "e₆")]
    parts = [
        _card(32, 98, 424, 414, "Worked Graph G  (|V| = 5, |E| = 6)", "moss"),
    ]
    # Shift graph down slightly inside left card so v4 fits cleanly under header (y=128 -> 165)
    pts = {
        "v1": (118, 255),
        "v2": (294, 255),
        "v3": (206, 378),
        "v4": (206, 174),
        "v5": (382, 378),
    }
    for u, v, lb in edges:
        x1, y1 = pts[u]
        x2, y2 = pts[v]
        parts.append(graph_edge(x1, y1, x2, y2, lb, PAL["ink2"], 2.3, False, 20, label_offset=13))
    # Highlight odd vertices in clay, even in moss
    node_meta = [
        ("v1", "v₁", "3 (odd)", True),
        ("v2", "v₂", "3 (odd)", True),
        ("v3", "v₃", "3 (odd)", True),
        ("v4", "v₄", "2 (even)", False),
        ("v5", "v₅", "1 (odd)", True),
    ]
    badge_pos = {
        "v1": (118, 294),
        "v2": (294, 294),
        "v3": (206, 418),
        "v4": (206, 138),
        "v5": (382, 418),
    }
    for key, lb, deg_txt, is_odd in node_meta:
        cx, cy = pts[key]
        if is_odd:
            parts.append(_node(cx, cy, lb, 20, PAL["clay_bg"], PAL["clay"], PAL["clay"]))
            bx, by = badge_pos[key]
            parts.append(_pill(bx, by, deg_txt, PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=66, h=20, font_size=10))
        else:
            parts.append(_node(cx, cy, lb, 20, PAL["moss_bg"], PAL["moss"], PAL["moss"]))
            bx, by = badge_pos[key]
            parts.append(_pill(bx, by, deg_txt, PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=72, h=20, font_size=10))

    # Legend inside left card
    parts.append(_pill(138, 476, "Odd-deg vertex (4 total)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=178, h=24, font_size=10.5, mono=False))
    parts.append(_pill(334, 476, "Even-deg vertex (1 total)", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=178, h=24, font_size=10.5, mono=False))

    # Right top card: Proof of Handshaking Lemma
    parts.extend([
        _card(476, 98, 452, 200, "Theorem 1: Handshaking Lemma", "ochre"),
        rect_box(496, 140, 412, 46, "∑ deg(v)  =  2 |E|", "Every edge e = {u, v} contributes +1 to deg(u) and +1 to deg(v)", PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], rx=10, title_size=16, mono=True),
        _text(496, 212, "Worked Verification on G:", 12, PAL["ink"], "700"),
        _text(496, 236, "deg(v₁)+deg(v₂)+deg(v₃)+deg(v₄)+deg(v₅)", 11.5, PAL["ink2"], "400", mono=True),
        _text(496, 258, "= 3 + 3 + 3 + 2 + 1  =  12  =  2 × 6  ✓", 12.5, PAL["moss"], "700", mono=True),
        _text(496, 282, "Double-counting: each of the 6 edges has exactly 2 endpoints.", 11.5, PAL["muted"]),

        # Right bottom card: Odd-Degree Corollary
        _card(476, 314, 452, 198, "Corollary: Even Count of Odd-Degree Vertices", "clay"),
        _text(496, 366, "Partition V into Even (Vₑ) and Odd (Vₒ) vertices:", 12, PAL["ink"], "700"),
        _text(496, 392, "∑(v∈Vₑ) deg(v)  +  ∑(v∈Vₒ) deg(v)  =  2|E|  (EVEN)", 11.5, PAL["ink2"], "700", mono=True),
        _text(496, 418, "Since ∑(v∈Vₑ) deg(v) is EVEN, ∑(v∈Vₒ) deg(v) MUST be EVEN.", 11.5, PAL["ink2"]),
        _text(496, 442, "An odd sum of odd numbers is odd ⇒ |Vₒ| MUST be EVEN.", 11.5, PAL["clay"], "700"),
        _pill(604, 480, "Pair 1: {v₁, v₂}", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=138, h=24, font_size=11),
        _pill(772, 480, "Pair 2: {v₃, v₅}", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=138, h=24, font_size=11),
    ])
    svg = wrap_svg(
        "MTH-1.4",
        "Handshaking Lemma & Odd-Degree Vertex Corollary",
        "Double-counting edge endpoints proves ∑deg(v) = 2|E| and forces an even number of odd vertices",
        "\n  ".join(parts),
    )
    return _meta(
        "math-handshaking-proof",
        "sub-math-u1",
        "MTH-1.4",
        "Handshaking Lemma & Odd-Degree Vertex Corollary",
        "Visual proof of the Handshaking Lemma ∑deg(v) = 2|E| with worked 5-vertex graph and odd-degree pairing corollary.",
        ["handshaking-lemma", "degree-sum", "odd-vertices", "proof"],
        svg,
    )


def _d05_havel_hakimi_trace() -> dict:
    # Sequence (4, 3, 3, 2, 2, 2) -> graphic! Realized graph on A(4), B(3), C(3), D(2), E(2), F(2)
    rows = [
        ["Start", "(4, 3, 3, 2, 2, 2)", "d₁=4; sub 1 from next 4"],
        ["Step 1", "(2, 2, 1, 1, 2) → (2, 2, 2, 1, 1)", "Re-sort descending"],
        ["Step 2", "(1, 1, 1, 1)", "d₁=2; sub 1 from next 2"],
        ["Step 3", "(0, 1, 1) → (1, 1, 0)", "d₁=1; sub 1 from next 1"],
        ["Step 4", "(0, 0)", "All zeros ⇒ GRAPHIC ✓"],
    ]
    rfills = [None, None, None, None, PAL["moss_bg"]]
    rinks = [PAL["ink"], PAL["ink"], PAL["ink"], PAL["ink"], PAL["moss"]]

    # Realized graph on right: A(690,260), B(785,180), C(785,340), D(615,180), E(615,340), F(870,260)
    # Edges: (A,B),(A,C),(A,D),(A,E),(B,C),(B,F),(C,F),(D,E)
    pts = {
        "A": (708, 272),
        "B": (792, 188),
        "C": (792, 356),
        "D": (614, 188),
        "E": (614, 356),
        "F": (878, 272),
    }
    edges = [("A", "B"), ("A", "C"), ("A", "D"), ("A", "E"), ("B", "C"), ("B", "F"), ("C", "F"), ("D", "E")]

    parts = [
        _card(32, 98, 514, 414, "Havel-Hakimi Reduction Trace", "slate"),
        _text(50, 148, "Test sequence S = (4, 3, 3, 2, 2, 2)   [n = 6, ∑d = 16 even]", 12, PAL["ink"], "700", mono=True),
        _colored_table(
            48, 166, [68, 232, 182],
            ["Stage", "Sequence (Sorted)", "Rule Applied"],
            rows, row_h=34, header_fill=PAL["slate_bg"], header_ink=PAL["slate"],
            row_fills=rfills, row_inks=rinks, font_size=10.5,
        ),
        _card(48, 384, 482, 112, "Stopping Conditions (Algorithm Rules)", "ochre"),
        _text(64, 434, "✓ GRAPHIC: Sequence reduces to all zeros (0, 0, …, 0).", 11.5, PAL["moss"], "700"),
        _text(64, 458, "✗ NOT GRAPHIC: Any negative entry appears OR d₁ > remaining terms.", 11.5, PAL["brick"], "700"),
        _text(64, 482, "Example non-graphic: (5, 3, 2, 1, 1) → d₁ = 5 > 4 remaining terms.", 11, PAL["muted"], mono=True),

        _card(566, 98, 362, 414, "Realized Simple Graph G (|E| = 8)", "moss"),
    ]
    for u, v in edges:
        x1, y1 = pts[u]
        x2, y2 = pts[v]
        parts.append(graph_edge(x1, y1, x2, y2, "", PAL["moss"], 2.3, False, 20))
    degs = {"A": 4, "B": 3, "C": 3, "D": 2, "E": 2, "F": 2}
    for k, (cx, cy) in pts.items():
        fill = PAL["ochre_bg"] if degs[k] == 4 else (PAL["moss_bg"] if degs[k] == 3 else PAL["card"])
        st = PAL["ochre"] if degs[k] == 4 else (PAL["moss"] if degs[k] == 3 else PAL["slate"])
        parts.append(_node(cx, cy, f"{k}", 20, fill, st, PAL["ink"], 13))
        dy = -29 if k in ("D", "B") else (33 if k in ("E", "C") else (33 if k == "A" else -29))
        parts.append(_pill(cx, cy + dy, f"d={degs[k]}", PAL["rail"], PAL["border_strong"], st, w=44, h=18, font_size=10))

    parts.append(
        rect_box(586, 434, 322, 60, "Verified Degrees: (4, 3, 3, 2, 2, 2)", "A:4, B:3, C:3, D:2, E:2, F:2 • Simple, 0 loops", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], rx=10, title_size=12, mono=True)
    )
    svg = wrap_svg(
        "MTH-1.5",
        "Havel-Hakimi Algorithm: Graphic Sequence Reduction",
        "Iterative degree-sequence elimination and construction of a realizing simple graph",
        "\n  ".join(parts),
    )
    return _meta(
        "math-havel-hakimi-trace",
        "sub-math-u1",
        "MTH-1.5",
        "Havel-Hakimi Algorithm: Graphic Sequence Reduction",
        "Step-by-step Havel-Hakimi reduction proving (4,3,3,2,2,2) is graphic, paired with its realized 6-vertex, 8-edge simple graph.",
        ["havel-hakimi", "graphic-sequence", "degree-sequence", "algorithm"],
        svg,
    )


def _d06_special_graphs() -> dict:
    # 3x2 grid of cards: K4, K5, C5 on top; W4, Q3, K2,3 on bottom
    cw, ch = 286, 198
    xs = [34, 337, 640]
    ys = [98, 314]
    parts = []

    def poly_pts(cx, cy, rad, n, start_deg=-90):
        return [
            (cx + rad * math.cos(math.radians(start_deg + i * 360 / n)),
             cy + rad * math.sin(math.radians(start_deg + i * 360 / n)))
            for i in range(n)
        ]

    # 1. K4
    x0, y0 = xs[0], ys[0]
    parts.append(_card(x0, y0, cw, ch, "Complete Graph K₄", "moss"))
    k4 = [(x0+95, y0+62), (x0+191, y0+62), (x0+191, y0+142), (x0+95, y0+142)]
    for i in range(4):
        for j in range(i + 1, 4):
            parts.append(graph_edge(k4[i][0], k4[i][1], k4[j][0], k4[j][1], "", PAL["moss"], 1.9, False, 11))
    for idx, (px, py) in enumerate(k4):
        parts.append(_node(px, py, str(idx+1), 11, PAL["moss_bg"], PAL["moss"], PAL["moss"], 10))
    parts.append(_text(x0+cw/2, y0+182, "|V|=4, |E|=n(n-1)/2 = 6 • 3-regular", 11, PAL["ink2"], "700", "middle", mono=True))

    # 2. K5
    x0, y0 = xs[1], ys[0]
    parts.append(_card(x0, y0, cw, ch, "Complete Graph K₅", "clay"))
    k5 = poly_pts(x0+cw/2, y0+104, 52, 5, -90)
    for i in range(5):
        for j in range(i + 1, 5):
            parts.append(graph_edge(k5[i][0], k5[i][1], k5[j][0], k5[j][1], "", PAL["clay"], 1.7, False, 10))
    for idx, (px, py) in enumerate(k5):
        parts.append(_node(px, py, str(idx+1), 10, PAL["clay_bg"], PAL["clay"], PAL["clay"], 9.5))
    parts.append(_text(x0+cw/2, y0+182, "|V|=5, |E|=10 • Non-planar, 4-reg", 11, PAL["ink2"], "700", "middle", mono=True))

    # 3. C5
    x0, y0 = xs[2], ys[0]
    parts.append(_card(x0, y0, cw, ch, "Cycle Graph C₅", "ochre"))
    c5 = poly_pts(x0+cw/2, y0+104, 50, 5, -90)
    for i in range(5):
        j = (i + 1) % 5
        parts.append(graph_edge(c5[i][0], c5[i][1], c5[j][0], c5[j][1], "", PAL["ochre"], 2.3, False, 11))
    for idx, (px, py) in enumerate(c5):
        parts.append(_node(px, py, str(idx+1), 11, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 10))
    parts.append(_text(x0+cw/2, y0+182, "|V|=n=5, |E|=n=5 • 2-regular", 11, PAL["ink2"], "700", "middle", mono=True))

    # 4. W4 (C4 + hub = 5 vertices, 8 edges)
    x0, y0 = xs[0], ys[1]
    parts.append(_card(x0, y0, cw, ch, "Wheel Graph W₄ (C₄ + K₁)", "slate"))
    hub = (x0+cw/2, y0+104)
    rim = [(x0+90, y0+60), (x0+196, y0+60), (x0+196, y0+148), (x0+90, y0+148)]
    for i in range(4):
        j = (i + 1) % 4
        parts.append(graph_edge(rim[i][0], rim[i][1], rim[j][0], rim[j][1], "", PAL["slate"], 2.0, False, 11))
        parts.append(graph_edge(hub[0], hub[1], rim[i][0], rim[i][1], "", PAL["clay"], 1.8, False, 11))
    parts.append(_node(hub[0], hub[1], "h", 11, PAL["clay_bg"], PAL["clay"], PAL["clay"], 10))
    for idx, (px, py) in enumerate(rim):
        parts.append(_node(px, py, str(idx+1), 11, PAL["slate_bg"], PAL["slate"], PAL["slate"], 10))
    parts.append(_text(x0+cw/2, y0+182, "|V|=n+1=5, |E|=2n=8 • Hub deg=4", 11, PAL["ink2"], "700", "middle", mono=True))

    # 5. Q3 Hypercube (8 vertices, 12 edges)
    x0, y0 = xs[1], ys[1]
    parts.append(_card(x0, y0, cw, ch, "3-Cube Graph Q₃", "moss"))
    cx, cy = x0 + cw / 2, y0 + 104
    # Front square + back square shifted (+32, -22)
    f_sq = [(cx-48, cy-22), (cx+16, cy-22), (cx+16, cy+42), (cx-48, cy+42)]
    b_sq = [(cx-16, cy-46), (cx+48, cy-46), (cx+48, cy+18), (cx-16, cy+18)]
    for i in range(4):
        j = (i + 1) % 4
        parts.append(graph_edge(b_sq[i][0], b_sq[i][1], b_sq[j][0], b_sq[j][1], "", PAL["muted"], 1.6, False, 7, dashed=True))
    for i in range(4):
        parts.append(graph_edge(f_sq[i][0], f_sq[i][1], b_sq[i][0], b_sq[i][1], "", PAL["slate"], 1.7, False, 7))
    for i in range(4):
        j = (i + 1) % 4
        parts.append(graph_edge(f_sq[i][0], f_sq[i][1], f_sq[j][0], f_sq[j][1], "", PAL["moss"], 2.1, False, 7))
    for px, py in b_sq:
        parts.append(f'<circle cx="{px}" cy="{py}" r="6.5" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.8"/>')
    for px, py in f_sq:
        parts.append(f'<circle cx="{px}" cy="{py}" r="7" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2"/>')
    parts.append(_text(x0+cw/2, y0+182, "|V|=2³=8, |E|=3·2²=12 • 3-reg", 11, PAL["ink2"], "700", "middle", mono=True))

    # 6. K2,3 Complete Bipartite
    x0, y0 = xs[2], ys[1]
    parts.append(_card(x0, y0, cw, ch, "Complete Bipartite K₂,₃", "clay"))
    top_v = [(x0+104, y0+68), (x0+182, y0+68)]
    bot_v = [(x0+74, y0+142), (x0+143, y0+142), (x0+212, y0+142)]
    for ux, uy in top_v:
        for vx, vy in bot_v:
            parts.append(graph_edge(ux, uy, vx, vy, "", PAL["ink2"], 1.7, False, 11))
    for i, (px, py) in enumerate(top_v):
        parts.append(_node(px, py, f"u{i+1}", 11, PAL["moss_bg"], PAL["moss"], PAL["moss"], 9.5))
    for i, (px, py) in enumerate(bot_v):
        parts.append(_node(px, py, f"v{i+1}", 11, PAL["clay_bg"], PAL["clay"], PAL["clay"], 9.5))
    parts.append(_text(x0+cw/2, y0+182, "|V|=m+n=5, |E|=m·n=6 • 2-color", 11, PAL["ink2"], "700", "middle", mono=True))

    svg = wrap_svg(
        "MTH-1.6",
        "Special Graph Families: K₄, K₅, C₅, W₄, Q₃ & K₂,₃",
        "Canonical node-edge structures with vertex count |V|, edge formula |E|, and regularity",
        "\n  ".join(parts),
    )
    return _meta(
        "math-special-graphs",
        "sub-math-u1",
        "MTH-1.6",
        "Special Graph Families: K₄, K₅, C₅, W₄, Q₃ & K₂,₃",
        "Six foundational graph families drawn with exact topology and |V|, |E| formulas: complete, cycle, wheel, hypercube, and complete bipartite.",
        ["special-graphs", "complete", "cycle", "wheel", "hypercube", "bipartite"],
        svg,
    )


def _d07_bipartite_2color() -> dict:
    # Left: Bipartite graph V1 (moss) vs V2 (clay) — valid 2-coloring
    v1 = [(130, 195, "u₁"), (130, 295, "u₂"), (130, 395, "u₃")]
    v2 = [(350, 195, "v₁"), (350, 295, "v₂"), (350, 395, "v₃")]
    bip_edges = [(0, 0), (0, 1), (1, 0), (1, 2), (2, 1), (2, 2)]

    # Right: Odd cycles C3 and C5 conflict counterexamples
    c3 = [(620, 196, "a"), (565, 292, "b"), (675, 292, "c")]
    c5_cx, c5_cy, c5_r = 815, 250, 56
    c5 = [
        (c5_cx + c5_r * math.cos(math.radians(-90 + i * 72)),
         c5_cy + c5_r * math.sin(math.radians(-90 + i * 72)),
         f"w{i+1}")
        for i in range(5)
    ]

    parts = [
        # Left card: Bipartite
        _card(32, 98, 434, 414, "✓ Bipartite Graph  (2-Colorable, χ(G) = 2)", "moss"),
        f'<rect x="86" y="148" width="88" height="286" rx="18" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}" stroke-dasharray="5,4"/>',
        f'<rect x="306" y="148" width="88" height="286" rx="18" fill="{PAL["clay_bg"]}" stroke="{PAL["clay_bd"]}" stroke-dasharray="5,4"/>',
        _text(130, 168, "Set V₁", 12, PAL["moss"], "700", "middle", mono=True),
        _text(350, 168, "Set V₂", 12, PAL["clay"], "700", "middle", mono=True),
    ]
    for i, j in bip_edges:
        parts.append(graph_edge(v1[i][0], v1[i][1], v2[j][0], v2[j][1], "", PAL["ink2"], 2.1, False, 20))
    for x, y, lb in v1:
        parts.append(_node(x, y, lb, 20, PAL["moss_bg"], PAL["moss"], PAL["moss"]))
    for x, y, lb in v2:
        parts.append(_node(x, y, lb, 20, PAL["clay_bg"], PAL["clay"], PAL["clay"]))
    parts.append(
        rect_box(52, 446, 394, 52, "No edge inside V₁ or inside V₂", "Every edge crosses between Moss (V₁) and Clay (V₂)", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], rx=10, title_size=12)
    )

    # Right card: Odd cycle counterexamples
    parts.extend([
        _card(488, 98, 440, 414, "✗ Non-Bipartite: Odd Cycle Conflict", "brick"),
        _text(620, 152, "C₃ (Length 3 — Odd)", 12, PAL["brick"], "700", "middle", mono=True),
        _text(815, 152, "C₅ (Length 5 — Odd)", 12, PAL["brick"], "700", "middle", mono=True),
        # C3 edges
        graph_edge(c3[0][0], c3[0][1], c3[1][0], c3[1][1], "", PAL["ink2"], 2.2, False, 18),
        graph_edge(c3[0][0], c3[0][1], c3[2][0], c3[2][1], "", PAL["ink2"], 2.2, False, 18),
        graph_edge(c3[1][0], c3[1][1], c3[2][0], c3[2][1], "!", PAL["brick"], 3.0, False, 18, label_offset=16),
        _node(c3[0][0], c3[0][1], "a", 18, PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        _node(c3[1][0], c3[1][1], "b", 18, PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        _node(c3[2][0], c3[2][1], "c", 18, PAL["clay_bg"], PAL["brick"], PAL["brick"]),
        _pill(620, 344, "b–c same color!", PAL["brick_bg"], "#E4B4B1", PAL["brick"], w=124, h=22, font_size=10.5),
    ])
    # C5 edges
    c5_colors = [
        (PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        (PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        (PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        (PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        (PAL["moss_bg"], PAL["brick"], PAL["brick"]),
    ]
    for i in range(5):
        j = (i + 1) % 5
        is_conflict = (i == 4 and j == 0)
        parts.append(
            graph_edge(
                c5[i][0], c5[i][1], c5[j][0], c5[j][1],
                "!" if is_conflict else "",
                PAL["brick"] if is_conflict else PAL["ink2"],
                3.0 if is_conflict else 2.1, False, 16, label_offset=-14
            )
        )
    for i, (px, py, lb) in enumerate(c5):
        f, s, tc = c5_colors[i]
        parts.append(_node(px, py, lb, 16, f, s, tc, 11))
    parts.append(_pill(815, 344, "w₅–w₁ conflict!", PAL["brick_bg"], "#E4B4B1", PAL["brick"], w=124, h=22, font_size=10.5))

    parts.extend([
        rect_box(508, 378, 400, 120, "", "", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ink"], rx=10),
        _text(708, 404, "König's Characterization Theorem", 13, PAL["ochre"], "700", "middle"),
        _text(708, 430, "G is Bipartite  ⇔  G has NO odd-length cycles", 12.5, PAL["ink"], "700", "middle", mono=True),
        _text(708, 456, "BFS 2-Color Test: color start Moss, alternate each level;", 11.5, PAL["ink2"], "400", "middle"),
        _text(708, 478, "any edge between same-level nodes exposes an odd cycle.", 11.5, PAL["ink2"], "400", "middle"),
    ])

    svg = wrap_svg(
        "MTH-1.7",
        "Bipartite Graphs, 2-Colorability & Odd-Cycle Conflicts",
        "Valid partition into V₁ ∪ V₂ compared with C₃ and C₅ odd-cycle obstructions",
        "\n  ".join(parts),
    )
    return _meta(
        "math-bipartite-2color",
        "sub-math-u1",
        "MTH-1.7",
        "Bipartite Graphs, 2-Colorability & Odd-Cycle Conflicts",
        "Contrasts a 2-colorable bipartite graph (V₁ vs V₂) against odd cycles C₃ and C₅ that trigger color conflicts, summarizing König's theorem.",
        ["bipartite", "2-coloring", "odd-cycle", "konig-theorem"],
        svg,
    )


def _d08_subgraphs_complement() -> dict:
    # 4 panels in a row: Original G, Spanning Subgraph, Induced G[W], Complement G-bar
    # Base 4-vertex layout inside each 212px card
    # Edges of G: (1,2), (1,3), (2,3), (3,4) -> |E(G)| = 4; Complement: (1,4), (2,4) -> |E(G-bar)| = 2
    cw, ch = 212, 316
    xs = [32, 260, 488, 716]
    y0 = 98

    def rel_pts(x0):
        return {
            1: (x0 + 58, y0 + 104),
            2: (x0 + 154, y0 + 104),
            3: (x0 + 154, y0 + 216),
            4: (x0 + 58, y0 + 216),
        }

    parts = []
    # Panel 1: Original G
    x0 = xs[0]
    p = rel_pts(x0)
    parts.append(_card(x0, y0, cw, ch, "1. Original Graph G", "moss"))
    for u, v in [(1, 2), (1, 3), (2, 3), (3, 4)]:
        parts.append(graph_edge(p[u][0], p[u][1], p[v][0], p[v][1], "", PAL["moss"], 2.3, False, 17))
    for k, (px, py) in p.items():
        parts.append(_node(px, py, f"v{k}", 17, PAL["moss_bg"], PAL["moss"], PAL["moss"], 12))
    parts.append(_text(x0+cw/2, y0+266, "V = {v₁,v₂,v₃,v₄}", 11, PAL["ink2"], "700", "middle", mono=True))
    parts.append(_text(x0+cw/2, y0+288, "|E(G)| = 4 edges", 11.5, PAL["moss"], "700", "middle", mono=True))

    # Panel 2: Spanning Subgraph
    x0 = xs[1]
    p = rel_pts(x0)
    parts.append(_card(x0, y0, cw, ch, "2. Spanning Subgraph", "slate"))
    parts.append(graph_edge(p[1][0], p[1][1], p[3][0], p[3][1], "", PAL["border_strong"], 1.5, False, 17, dashed=True))
    for u, v in [(1, 2), (2, 3), (3, 4)]:
        parts.append(graph_edge(p[u][0], p[u][1], p[v][0], p[v][1], "", PAL["slate"], 2.4, False, 17))
    for k, (px, py) in p.items():
        parts.append(_node(px, py, f"v{k}", 17, PAL["slate_bg"], PAL["slate"], PAL["slate"], 12))
    parts.append(_text(x0+cw/2, y0+266, "V(H) = V(G) (all 4)", 11, PAL["ink2"], "700", "middle", mono=True))
    parts.append(_text(x0+cw/2, y0+288, "E(H) ⊆ E(G), |E|=3", 11.5, PAL["slate"], "700", "middle", mono=True))

    # Panel 3: Induced Subgraph G[W]
    x0 = xs[2]
    p = rel_pts(x0)
    parts.append(_card(x0, y0, cw, ch, "3. Induced G[W]", "ochre"))
    parts.append(graph_edge(p[3][0], p[3][1], p[4][0], p[4][1], "", PAL["border_strong"], 1.4, False, 17, dashed=True))
    for u, v in [(1, 2), (1, 3), (2, 3)]:
        parts.append(graph_edge(p[u][0], p[u][1], p[v][0], p[v][1], "", PAL["ochre"], 2.4, False, 17))
    for k in (1, 2, 3):
        parts.append(_node(p[k][0], p[k][1], f"v{k}", 17, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 12))
    parts.append(f'<circle cx="{p[4][0]}" cy="{p[4][1]}" r="17" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-dasharray="4,3" stroke-width="1.6"/>')
    parts.append(_text(p[4][0], p[4][1]+4, "v4", 11, PAL["muted"], "400", "middle", mono=True))
    parts.append(_text(x0+cw/2, y0+266, "W = {v₁, v₂, v₃}", 11, PAL["ink2"], "700", "middle", mono=True))
    parts.append(_text(x0+cw/2, y0+288, "Keeps ALL edges in W", 11, PAL["ochre"], "700", "middle", mono=True))

    # Panel 4: Complement G-bar
    x0 = xs[3]
    p = rel_pts(x0)
    parts.append(_card(x0, y0, cw, ch, "4. Complement G̅", "clay"))
    for u, v in [(1, 2), (1, 3), (2, 3), (3, 4)]:
        parts.append(graph_edge(p[u][0], p[u][1], p[v][0], p[v][1], "", PAL["border"], 1.3, False, 17, dashed=True))
    for u, v in [(1, 4), (2, 4)]:
        parts.append(graph_edge(p[u][0], p[u][1], p[v][0], p[v][1], "", PAL["clay"], 2.6, False, 17))
    for k, (px, py) in p.items():
        parts.append(_node(px, py, f"v{k}", 17, PAL["clay_bg"], PAL["clay"], PAL["clay"], 12))
    parts.append(_text(x0+cw/2, y0+266, "uv ∈ E(G̅) ⇔ uv ∉ E(G)", 10.5, PAL["ink2"], "700", "middle", mono=True))
    parts.append(_text(x0+cw/2, y0+288, "|E(G̅)| = 2 edges", 11.5, PAL["clay"], "700", "middle", mono=True))

    # Bottom identity banner
    parts.extend([
        _card(32, 430, 896, 84, "Edge Complementarity Identity", "rail"),
        _pill(224, 484, "|E(G)| + |E(G̅)| = n(n − 1) / 2", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=320, h=30, font_size=12.5),
        _text(406, 488, "Here (n=4):  4 + 2 = 4(3)/2 = 6 = |E(K₄)|  ⇒  G ∪ G̅ = Kₙ", 12, PAL["ink"], "700", "start", mono=True),
    ])

    svg = wrap_svg(
        "MTH-1.8",
        "Subgraphs & Graph Complement (G, Spanning, Induced, G̅)",
        "Visual distinction between spanning subgraphs, vertex-induced subgraphs, and edge complements",
        "\n  ".join(parts),
    )
    return _meta(
        "math-subgraphs-complement",
        "sub-math-u1",
        "MTH-1.8",
        "Subgraphs & Graph Complement (G, Spanning, Induced, G̅)",
        "Side-by-side comparison of original graph G, spanning subgraph, induced subgraph G[W], and complement G̅ verifying |E(G)|+|E(G̅)| = n(n-1)/2.",
        ["subgraphs", "spanning-subgraph", "induced-subgraph", "complement"],
        svg,
    )


def _d09_adj_incidence_matrix() -> dict:
    # 4-vertex graph G: e1=(v1,v2), e2=(v2,v3), e3=(v3,v4), e4=(v1,v3)
    pts = {
        "v1": (94, 210),
        "v2": (236, 210),
        "v3": (236, 355),
        "v4": (94, 355),
    }
    parts = [
        _card(32, 98, 264, 414, "Graph G  (|V|=4, |E|=4)", "moss"),
        graph_edge(94, 210, 236, 210, "e₁", PAL["moss"], 2.3, False, 20, label_offset=-15),
        graph_edge(236, 210, 236, 355, "e₂", PAL["moss"], 2.3, False, 20, label_offset=18),
        graph_edge(236, 355, 94, 355, "e₃", PAL["moss"], 2.3, False, 20, label_offset=16),
        graph_edge(94, 210, 236, 355, "e₄", PAL["clay"], 2.3, False, 20, label_offset=-15),
        _node(94, 210, "v₁", 20, PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        _node(236, 210, "v₂", 20, PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        _node(236, 355, "v₃", 20, PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        _node(94, 355, "v₄", 20, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"]),
        rect_box(48, 414, 232, 80, "Edge List", "e₁={v₁,v₂}   e₂={v₂,v₃}\ne₃={v₃,v₄}   e₄={v₁,v₃}", PAL["rail"], PAL["border_strong"], PAL["ink"], rx=10, title_size=12, mono=True),
    ]
    # Replace sub multiline cleanly
    parts[-1] = (
        f'<rect x="48" y="414" width="232" height="82" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>'
        + _text(164, 436, "Edge Definitions", 12, PAL["ink"], "700", "middle")
        + _text(164, 458, "e₁={v₁,v₂}   e₂={v₂,v₃}", 11.5, PAL["ink2"], "700", "middle", mono=True)
        + _text(164, 480, "e₃={v₃,v₄}   e₄={v₁,v₃}", 11.5, PAL["ink2"], "700", "middle", mono=True)
    )

    # Middle Card: 4x4 Adjacency Matrix A
    parts.extend([
        _card(314, 98, 298, 414, "Adjacency Matrix A (4 × 4)", "slate"),
        _text(463, 152, "A[i][j] = 1 if {vᵢ, vⱼ} ∈ E, else 0", 11, PAL["slate"], "700", "middle", mono=True),
        _colored_table(
            330, 170, [42, 42, 42, 42, 42, 56],
            ["A", "v₁", "v₂", "v₃", "v₄", "∑Row"],
            [
                ["v₁", "0", "1", "1", "0", "2"],
                ["v₂", "1", "0", "1", "0", "2"],
                ["v₃", "1", "1", "0", "1", "3"],
                ["v₄", "0", "0", "1", "0", "1"],
            ],
            row_h=34, header_fill=PAL["slate_bg"], header_ink=PAL["slate"], font_size=11.5,
        ),
        _card(330, 360, 266, 134, "Key Properties of A", "rail"),
        _text(344, 408, "• Symmetric: A = Aᵀ", 11.5, PAL["ink"], "700", mono=True),
        _text(344, 432, "• Diagonal = 0 (no loops)", 11.5, PAL["ink2"]),
        _text(344, 456, "• Row i sum = deg(vᵢ)", 11.5, PAL["moss"], "700"),
        _text(344, 480, "• Space: O(|V|²) = O(n²)", 11.5, PAL["muted"], mono=True),
    ])

    # Right Card: 4x4 Incidence Matrix M
    parts.extend([
        _card(630, 98, 298, 414, "Incidence Matrix M (4 × 4)", "clay"),
        _text(779, 152, "M[i][k] = 1 if vᵢ incident to eₖ", 11, PAL["clay"], "700", "middle", mono=True),
        _colored_table(
            646, 170, [42, 42, 42, 42, 42, 56],
            ["M", "e₁", "e₂", "e₃", "e₄", "∑Row"],
            [
                ["v₁", "1", "0", "0", "1", "2"],
                ["v₂", "1", "1", "0", "0", "2"],
                ["v₃", "0", "1", "1", "1", "3"],
                ["v₄", "0", "0", "1", "0", "1"],
                ["∑Col", "2", "2", "2", "2", "8"],
            ],
            row_h=31, header_fill=PAL["clay_bg"], header_ink=PAL["clay"],
            row_fills=[None, None, None, None, PAL["ochre_bg"]],
            row_inks=[PAL["ink"], PAL["ink"], PAL["ink"], PAL["ink"], PAL["ochre"]],
            font_size=11.5,
        ),
        _card(646, 376, 266, 118, "Key Properties of M", "rail"),
        _text(660, 424, "• Every col sum = 2 (endpoints)", 11.5, PAL["ochre"], "700"),
        _text(660, 448, "• Row i sum = deg(vᵢ)", 11.5, PAL["moss"], "700"),
        _text(660, 472, "• Space: O(|V|·|E|); handles multi", 11, PAL["muted"], mono=True),
    ])

    svg = wrap_svg(
        "MTH-1.9",
        "Matrix Representations: Adjacency A vs Incidence M",
        "Exact 4×4 Adjacency and Incidence matrices for a 4-vertex graph with row and column sums",
        "\n  ".join(parts),
    )
    return _meta(
        "math-adj-incidence-matrix",
        "sub-math-u1",
        "MTH-1.9",
        "Matrix Representations: Adjacency A vs Incidence M",
        "Draws a 4-vertex, 4-edge graph alongside its exact 4×4 Adjacency Matrix A and 4×4 Incidence Matrix M with degree row sums and column sums.",
        ["adjacency-matrix", "incidence-matrix", "graph-representation", "unit1"],
        svg,
    )


# ===========================================================================
# UNIT 2 DIAGRAMS (MTH-2.1 .. MTH-2.7)
# ===========================================================================

def _d10_unit2_map() -> dict:
    parts = [
        rect_box(245, 102, 470, 48, "UNIT 2: ISOMORPHISM, CONNECTIVITY & TREES", "MTH-115-T • Structural Equivalence, Traversability & Hierarchies", PAL["slate_bg"], PAL["slate"], PAL["slate"], rx=12, title_size=14),

        _card(36, 188, 204, 210, "1. Isomorphism", "moss"),
        _text(50, 240, "• Bijection f: V₁ → V₂", 11.5, PAL["moss"], "700", mono=True),
        _text(50, 264, "• Preserves adjacency", 11.5, PAL["ink2"]),
        _text(50, 286, "• Same |V| and |E|", 11.5, PAL["ink2"]),
        _text(50, 308, "• Same degree sequence", 11.5, PAL["ink2"]),
        _text(50, 330, "• Same cycle lengths", 11.5, PAL["ink2"]),
        _text(50, 352, "• Necessary ≠ Sufficient", 11.5, PAL["clay"], "700"),
        _pill(138, 378, "G₁ ≅ G₂", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=140),

        _card(262, 188, 204, 210, "2. Walks & Cycles", "clay"),
        _text(276, 240, "• Walk → Trail → Path", 11.5, PAL["clay"], "700", mono=True),
        _text(276, 264, "• Closed Walk & Cycle", 11.5, PAL["ink2"]),
        _text(276, 286, "• Euler: every EDGE", 11.5, PAL["ink2"]),
        _text(276, 308, "• All even deg ⇒ Circuit", 11.5, PAL["ink2"]),
        _text(276, 330, "• Hamilton: every VERTEX", 11.5, PAL["ink2"]),
        _text(276, 352, "• Dirac: deg ≥ n/2", 11.5, PAL["ink2"]),
        _pill(364, 378, "Königsberg (1736)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=156),

        _card(488, 188, 204, 210, "3. Connectivity", "ochre"),
        _text(502, 240, "• Components c(G)", 11.5, PAL["ochre"], "700", mono=True),
        _text(502, 264, "• Cut-Vertex (Artic.)", 11.5, PAL["ink2"]),
        _text(502, 286, "• Bridge (Cut-Edge)", 11.5, PAL["ink2"]),
        _text(502, 308, "• κ(G) ≤ λ(G) ≤ δ(G)", 11.5, PAL["ink2"], mono=True),
        _text(502, 330, "• Strong vs Weak (Di)", 11.5, PAL["ink2"]),
        _text(502, 352, "• Fault-tolerant nets", 11.5, PAL["ink2"]),
        _pill(590, 378, "Whitney's Inequality", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=164),

        _card(714, 188, 210, 210, "4. Trees & Binary", "slate"),
        _text(728, 240, "• Connected + Acyclic", 11.5, PAL["slate"], "700", mono=True),
        _text(728, 264, "• |E| = n − 1 edges", 11.5, PAL["ink2"]),
        _text(728, 286, "• Unique u–v path", 11.5, PAL["ink2"]),
        _text(728, 308, "• Forest: |E| = n − k", 11.5, PAL["ink2"]),
        _text(728, 330, "• Full / Complete BT", 11.5, PAL["ink2"]),
        _text(728, 352, "• Pre / In / Postorder", 11.5, PAL["ink2"]),
        _pill(819, 378, "Min connected graph", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=166),

        arrow(350, 150, 138, 186, PAL["moss"], "arr-moss", width=1.8),
        arrow(430, 150, 364, 186, PAL["clay"], "arr-clay", width=1.8),
        arrow(530, 150, 590, 186, PAL["ochre"], "arr", width=1.8),
        arrow(610, 150, 819, 186, PAL["slate"], "arr-slate", width=1.8),
        arrow(240, 293, 260, 293, PAL["ink2"], "arr", width=1.8),
        arrow(466, 293, 486, 293, PAL["ink2"], "arr", width=1.8),
        arrow(692, 293, 712, 293, PAL["ink2"], "arr", width=1.8),

        _card(36, 420, 888, 94, "Unit 2 Core Theorems", "rail"),
        _pill(160, 478, "Tree: |E| = n − 1", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=190, h=28, font_size=12),
        _pill(384, 478, "Euler: 0 or 2 odd deg", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=210, h=28, font_size=12),
        _pill(614, 478, "κ(G) ≤ λ(G) ≤ δ(G)", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=200, h=28, font_size=12),
        _pill(824, 478, "NLR / LNR / LRN", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=168, h=28, font_size=12),
    ]
    svg = wrap_svg(
        "MTH-2.1",
        "Unit 2 Concept Map: Isomorphism, Connectivity & Trees",
        "Roadmap across graph equivalence, traversability, cut-sets, and tree hierarchies",
        "\n  ".join(parts),
    )
    return _meta(
        "math-unit2-map",
        "sub-math-u2",
        "MTH-2.1",
        "Unit 2 Concept Map: Isomorphism, Connectivity & Trees",
        "Overview of Unit 2 connecting graph isomorphism, walks/Euler/Hamilton paths, connectivity cut-sets, and trees.",
        ["unit2", "concept-map", "isomorphism", "connectivity", "trees"],
        svg,
    )


def _d11_isomorphism_bijection() -> dict:
    # House Graph G1 vs Crossed-Envelope G2
    # Bijection: f(u1)=v3, f(u2)=v1, f(u3)=v5, f(u4)=v4, f(u5)=v2
    g1 = {
        "u1": (166, 164),  # deg 2 (roof)
        "u2": (96, 240),   # deg 3
        "u3": (236, 240),  # deg 3
        "u4": (96, 352),   # deg 2
        "u5": (236, 352),  # deg 2
    }
    e1 = [("u1", "u2"), ("u1", "u3"), ("u2", "u3"), ("u2", "u4"), ("u3", "u5"), ("u4", "u5")]

    g2 = {
        "v1": (668, 174),  # deg 3 = f(u2)
        "v2": (856, 174),  # deg 2 = f(u5)
        "v3": (762, 260),  # deg 2 = f(u1) (center)
        "v4": (668, 352),  # deg 2 = f(u4)
        "v5": (856, 352),  # deg 3 = f(u3)
    }
    # Mapped edges: (v3,v1), (v3,v5), (v1,v5), (v1,v4), (v5,v2), (v4,v2)
    e2 = [("v3", "v1"), ("v3", "v5"), ("v1", "v4"), ("v5", "v2"), ("v4", "v2")]

    parts = [
        _card(32, 98, 272, 304, "Graph G₁ (House Drawing)", "moss"),
    ]
    for a, b in e1:
        parts.append(graph_edge(g1[a][0], g1[a][1], g1[b][0], g1[b][1], "", PAL["moss"], 2.3, False, 19))
    for k, (px, py) in g1.items():
        deg3 = k in ("u2", "u3")
        parts.append(_node(px, py, k, 19, PAL["clay_bg"] if deg3 else PAL["moss_bg"], PAL["clay"] if deg3 else PAL["moss"], PAL["clay"] if deg3 else PAL["moss"]))

    # Middle Bijection panel
    parts.extend([
        _card(324, 98, 272, 304, "Exact Bijection  f : V₁ → V₂", "ochre"),
        _text(460, 150, "Adjacency preserved: uv∈E₁ ⇔ f(u)f(v)∈E₂", 10.5, PAL["ochre"], "700", "middle", mono=True),
    ])
    bijections = [
        ("u₁ (d=2)", "v₃ (d=2)", PAL["moss"]),
        ("u₂ (d=3)", "v₁ (d=3)", PAL["clay"]),
        ("u₃ (d=3)", "v₅ (d=3)", PAL["clay"]),
        ("u₄ (d=2)", "v₄ (d=2)", PAL["moss"]),
        ("u₅ (d=2)", "v₂ (d=2)", PAL["moss"]),
    ]
    for idx, (lhs, rhs, col) in enumerate(bijections):
        yy = 186 + idx * 42
        bg = PAL["clay_bg"] if col == PAL["clay"] else PAL["moss_bg"]
        bd = PAL["clay_bd"] if col == PAL["clay"] else PAL["moss_bd"]
        parts.append(_pill(384, yy, lhs, bg, bd, col, w=82, h=26, font_size=11))
        parts.append(arrow(428, yy, 490, yy, col, "arr-clay" if col == PAL["clay"] else "arr-moss", width=2))
        parts.append(_pill(536, yy, rhs, bg, bd, col, w=82, h=26, font_size=11))

    # Right Graph G2
    parts.append(_card(616, 98, 312, 304, "Graph G₂ (Crossed Drawing)", "slate"))
    # Draw (v1,v5) slightly curved around v3 so it doesn't visually collide with v3
    parts.append(_curved_edge(g2["v1"][0], g2["v1"][1], g2["v5"][0], g2["v5"][1], bend=-54, color=PAL["slate"], width=2.3, r=19))
    for a, b in e2:
        parts.append(graph_edge(g2[a][0], g2[a][1], g2[b][0], g2[b][1], "", PAL["slate"], 2.3, False, 19))
    for k, (px, py) in g2.items():
        deg3 = k in ("v1", "v5")
        parts.append(_node(px, py, k, 19, PAL["clay_bg"] if deg3 else PAL["slate_bg"], PAL["clay"] if deg3 else PAL["slate"], PAL["clay"] if deg3 else PAL["slate"]))

    # Bottom Invariant Checklist
    parts.extend([
        _card(32, 418, 896, 96, "Isomorphism Invariant Checklist  (G₁ ≅ G₂ Verified)", "rail"),
        _pill(144, 478, "✓ |V₁| = |V₂| = 5", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=178, h=28, font_size=11.5),
        _pill(344, 478, "✓ |E₁| = |E₂| = 6", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=178, h=28, font_size=11.5),
        _pill(572, 478, "✓ Deg Seq: (3,3,2,2,2)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=224, h=28, font_size=11.5),
        _pill(802, 478, "✓ Cycles: one C₃, one C₄", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=206, h=28, font_size=11.5),
    ])

    svg = wrap_svg(
        "MTH-2.2",
        "Graph Isomorphism & Adjacency-Preserving Bijection",
        "Two distinct drawings of the 5-vertex House Graph linked by an exact bijection f(uᵢ) = vⱼ",
        "\n  ".join(parts),
    )
    return _meta(
        "math-isomorphism-bijection",
        "sub-math-u2",
        "MTH-2.2",
        "Graph Isomorphism & Adjacency-Preserving Bijection",
        "Demonstrates G₁ ≅ G₂ via explicit vertex bijection preserving degree-3 anchors, edge incidence, and cycle invariants.",
        ["isomorphism", "bijection", "invariants", "degree-sequence"],
        svg,
    )


def _d12_walk_trail_path_cycle() -> dict:
    # Base graph on A, B, C, D, E with edges (A,B),(B,C),(C,D),(D,B),(C,E),(A,D)
    pts = {
        "A": (92, 232),
        "B": (222, 174),
        "C": (356, 232),
        "D": (222, 338),
        "E": (356, 358),
    }
    edges = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "B"), ("C", "E"), ("A", "D")]
    parts = [
        _card(32, 98, 392, 414, "Reference Graph G  (5 Vertices, 6 Edges)", "moss"),
    ]
    # Highlight Path A->B->C->E in moss, Cycle B-C-D-B with ochre accents
    for u, v in edges:
        col = PAL["moss"] if (u, v) in (("A", "B"), ("B", "C"), ("C", "E")) else (PAL["ochre"] if (u, v) in (("C", "D"), ("D", "B")) else PAL["ink2"])
        w = 3.0 if col != PAL["ink2"] else 2.0
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], "", col, w, False, 20))
    for k, (px, py) in pts.items():
        fill = PAL["moss_bg"] if k in ("A", "E") else (PAL["ochre_bg"] if k == "D" else PAL["card"])
        st = PAL["moss"] if k in ("A", "B", "C", "E") else PAL["ochre"]
        parts.append(_node(px, py, k, 20, fill, st, PAL["ink"]))

    # Color legend inside left card
    parts.extend([
        _pill(144, 418, "Green: Path A→B→C→E", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=186, h=24, font_size=10.5),
        _pill(326, 418, "Gold: Cycle B→C→D→B", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=164, h=24, font_size=10.5),
        rect_box(50, 448, 356, 48, "Hierarchy: Cycle ⊂ Trail ⊂ Walk", "Every Path is a Trail; every Trail is a Walk (not vice versa)", PAL["rail"], PAL["border_strong"], PAL["ink2"], rx=10, title_size=12, mono=True),
    ])

    # Right side: Comparison Table of all 5 sequence types
    rows = [
        ["Walk", "YES", "YES", "Open", "A→B→C→B→D"],
        ["Trail", "NO", "YES", "Open", "A→B→C→D→B"],
        ["Path", "NO", "NO", "Open", "A→B→C→E"],
        ["Closed Walk", "YES", "YES", "Closed", "B→C→E→C→D→B"],
        ["Cycle", "NO", "Start=End", "Closed", "B→C→D→B"],
    ]
    rfills = [None, PAL["slate_bg"], PAL["moss_bg"], PAL["clay_bg"], PAL["ochre_bg"]]
    rinks = [PAL["ink"], PAL["slate"], PAL["moss"], PAL["clay"], PAL["ochre"]]

    parts.extend([
        _card(444, 98, 484, 414, "Repetition Rules & Worked Examples on G", "slate"),
        _colored_table(
            460, 146, [98, 72, 82, 66, 134],
            ["Concept", "Repeat E?", "Repeat V?", "Ends", "Example in G"],
            rows, row_h=44, header_fill=PAL["slate_bg"], header_ink=PAL["slate"],
            row_fills=rfills, row_inks=rinks, font_size=10.5,
        ),
        _card(460, 422, 452, 74, "Quick Memory Rule (Exam Tip)", "rail"),
        _text(686, 472, "Trail = distinct Edges • Path = distinct Vertices • Cycle = closed Path", 10.5, PAL["ink"], "700", "middle"),
    ])

    svg = wrap_svg(
        "MTH-2.3",
        "Walks, Trails, Paths, Closed Walks & Cycles",
        "Edge/vertex repetition constraints contrasted on a single 5-vertex reference graph",
        "\n  ".join(parts),
    )
    return _meta(
        "math-walk-trail-path-cycle",
        "sub-math-u2",
        "MTH-2.3",
        "Walks, Trails, Paths, Closed Walks & Cycles",
        "Illustrates Walk, Trail, Path, Closed Walk, and Cycle on one graph with an exact edge/vertex repetition comparison table.",
        ["walk", "trail", "path", "cycle", "closed-walk"],
        svg,
    )


def _d13_cut_vertex_bridge() -> dict:
    # Top card: Connected graph G (A-B-C triangle, bridge e=(C,D), D-E-F triangle)
    top_pts = {
        "A": (210, 162), "B": (210, 248), "C": (330, 205),
        "D": (590, 205), "E": (710, 162), "F": (710, 248),
    }
    parts = [
        _card(32, 98, 896, 186, "Original Connected Graph G  (c(G) = 1 Component)", "moss"),
        graph_edge(210, 162, 210, 248, "", PAL["moss"], 2.3, False, 19),
        graph_edge(210, 162, 330, 205, "", PAL["moss"], 2.3, False, 19),
        graph_edge(210, 248, 330, 205, "", PAL["moss"], 2.3, False, 19),
        # Bridge e=(C,D)
        graph_edge(330, 205, 590, 205, "e (Bridge)", PAL["brick"], 3.6, False, 19, label_offset=-18),
        graph_edge(590, 205, 710, 162, "", PAL["slate"], 2.3, False, 19),
        graph_edge(590, 205, 710, 248, "", PAL["slate"], 2.3, False, 19),
        graph_edge(710, 162, 710, 248, "", PAL["slate"], 2.3, False, 19),
        _node(210, 162, "A", 19, PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        _node(210, 248, "B", 19, PAL["moss_bg"], PAL["moss"], PAL["moss"]),
        _node(330, 205, "C", 21, PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        _node(590, 205, "D", 21, PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        _node(710, 162, "E", 19, PAL["slate_bg"], PAL["slate"], PAL["slate"]),
        _node(710, 248, "F", 19, PAL["slate_bg"], PAL["slate"], PAL["slate"]),
        _pill(330, 256, "Cut-Vertex C", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=104, h=20, font_size=10.5),
        _pill(590, 256, "Cut-Vertex D", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=104, h=20, font_size=10.5),
        _pill(460, 246, "Not on any cycle!", PAL["brick_bg"], "#E4B4B1", PAL["brick"], w=126, h=20, font_size=10.5),
    ]

    # Bottom-left: G - C (removing cut-vertex C)
    parts.extend([
        _card(32, 302, 434, 210, "After Removing Cut-Vertex C  →  G − {C}", "clay"),
        f'<rect x="52" y="346" width="114" height="122" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}" stroke-dasharray="5,4"/>',
        f'<rect x="242" y="346" width="204" height="122" rx="14" fill="{PAL["slate_bg"]}" stroke="{PAL["slate_bd"]}" stroke-dasharray="5,4"/>',
        graph_edge(108, 378, 108, 438, "", PAL["moss"], 2.2, False, 16),
        _node(108, 378, "A", 16, PAL["card"], PAL["moss"], PAL["moss"], 12),
        _node(108, 438, "B", 16, PAL["card"], PAL["moss"], PAL["moss"], 12),
        # Ghost C
        f'<circle cx="196" cy="408" r="15" fill="{PAL["brick_bg"]}" stroke="{PAL["brick"]}" stroke-dasharray="3,3" stroke-width="1.6"/>',
        _text(196, 412, "×C", 11, PAL["brick"], "700", "middle", mono=True),
        # Component 2: D-E-F
        graph_edge(282, 408, 392, 376, "", PAL["slate"], 2.2, False, 16),
        graph_edge(282, 408, 392, 440, "", PAL["slate"], 2.2, False, 16),
        graph_edge(392, 376, 392, 440, "", PAL["slate"], 2.2, False, 16),
        _node(282, 408, "D", 16, PAL["card"], PAL["slate"], PAL["slate"], 12),
        _node(392, 376, "E", 16, PAL["card"], PAL["slate"], PAL["slate"], 12),
        _node(392, 440, "F", 16, PAL["card"], PAL["slate"], PAL["slate"], 12),
        _text(249, 496, "c(G − C) = 2 > c(G)  ⇒  Vertex Connectivity κ(G) = 1", 11.5, PAL["clay"], "700", "middle", mono=True),
    ])

    # Bottom-right: G - e (removing bridge e)
    parts.extend([
        _card(494, 302, 434, 210, "After Removing Bridge e = (C, D)  →  G − {e}", "brick"),
        f'<rect x="514" y="346" width="166" height="122" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}" stroke-dasharray="5,4"/>',
        f'<rect x="742" y="346" width="166" height="122" rx="14" fill="{PAL["slate_bg"]}" stroke="{PAL["slate_bd"]}" stroke-dasharray="5,4"/>',
        graph_edge(552, 376, 552, 440, "", PAL["moss"], 2.2, False, 16),
        graph_edge(552, 376, 642, 408, "", PAL["moss"], 2.2, False, 16),
        graph_edge(552, 440, 642, 408, "", PAL["moss"], 2.2, False, 16),
        _node(552, 376, "A", 16, PAL["card"], PAL["moss"], PAL["moss"], 12),
        _node(552, 440, "B", 16, PAL["card"], PAL["moss"], PAL["moss"], 12),
        _node(642, 408, "C", 16, PAL["card"], PAL["moss"], PAL["moss"], 12),
        # Cut symbol
        _text(711, 412, "✂ e", 13, PAL["brick"], "700", "middle", mono=True),
        graph_edge(780, 408, 870, 376, "", PAL["slate"], 2.2, False, 16),
        graph_edge(780, 408, 870, 440, "", PAL["slate"], 2.2, False, 16),
        graph_edge(870, 376, 870, 440, "", PAL["slate"], 2.2, False, 16),
        _node(780, 408, "D", 16, PAL["card"], PAL["slate"], PAL["slate"], 12),
        _node(870, 376, "E", 16, PAL["card"], PAL["slate"], PAL["slate"], 12),
        _node(870, 440, "F", 16, PAL["card"], PAL["slate"], PAL["slate"], 12),
        _text(711, 496, "c(G − e) = 2 > c(G)  ⇒  Edge Connectivity λ(G) = 1", 11.5, PAL["brick"], "700", "middle", mono=True),
    ])

    svg = wrap_svg(
        "MTH-2.4",
        "Cut-Vertices (Articulation Points) & Bridges (Cut-Edges)",
        "Single-point failures whose removal increases the number of connected components c(G)",
        "\n  ".join(parts),
    )
    return _meta(
        "math-cut-vertex-bridge",
        "sub-math-u2",
        "MTH-2.4",
        "Cut-Vertices (Articulation Points) & Bridges (Cut-Edges)",
        "Shows a connected graph with cut-vertices C, D and bridge e=(C,D), alongside the disconnected components produced by removing each.",
        ["cut-vertex", "bridge", "cut-edge", "connectivity", "articulation-point"],
        svg,
    )


def _d14_euler_hamilton_konigsberg() -> dict:
    # 3 equal vertical panels (width 286 each): Königsberg | Eulerian Circuit | Hamiltonian Cycle
    cw, ch = 286, 414
    xs = [34, 337, 640]
    y0 = 98
    parts = []

    # Panel 1: Königsberg 7-Bridges Multigraph
    x0 = xs[0]
    parts.append(_card(x0, y0, cw, ch, "1. Königsberg (1736)", "brick"))
    # Nodes: B(North) top, A(Island) center, C(South) bottom, D(East) right
    ka, kb, kc, kd = (x0+112, y0+176), (x0+112, y0+86), (x0+112, y0+266), (x0+236, y0+176)
    parts.extend([
        _curved_edge(ka[0], ka[1], kb[0], kb[1], bend=-24, color=PAL["slate"], width=2.1, r=17),
        _curved_edge(ka[0], ka[1], kb[0], kb[1], bend=24, color=PAL["slate"], width=2.1, r=17),
        _curved_edge(ka[0], ka[1], kc[0], kc[1], bend=-24, color=PAL["slate"], width=2.1, r=17),
        _curved_edge(ka[0], ka[1], kc[0], kc[1], bend=24, color=PAL["slate"], width=2.1, r=17),
        graph_edge(ka[0], ka[1], kd[0], kd[1], "", PAL["slate"], 2.1, False, 17),
        graph_edge(kb[0], kb[1], kd[0], kd[1], "", PAL["slate"], 2.1, False, 17),
        graph_edge(kc[0], kc[1], kd[0], kd[1], "", PAL["slate"], 2.1, False, 17),
        _node(ka[0], ka[1], "A", 17, PAL["brick_bg"], PAL["brick"], PAL["brick"]),
        _node(kb[0], kb[1], "B", 17, PAL["brick_bg"], PAL["brick"], PAL["brick"]),
        _node(kc[0], kc[1], "C", 17, PAL["brick_bg"], PAL["brick"], PAL["brick"]),
        _node(kd[0], kd[1], "D", 17, PAL["brick_bg"], PAL["brick"], PAL["brick"]),
        _text(ka[0]-36, ka[1]+4, "d=5", 11, PAL["brick"], "700", "middle", mono=True),
        _text(kb[0]-36, kb[1]+4, "d=3", 11, PAL["brick"], "700", "middle", mono=True),
        _text(kc[0]-36, kc[1]+4, "d=3", 11, PAL["brick"], "700", "middle", mono=True),
        _text(kd[0], kd[1]+34, "d=3", 11, PAL["brick"], "700", "middle", mono=True),
        rect_box(x0+16, y0+308, cw-32, 90, "", "", PAL["brick_bg"], "#E4B4B1", PAL["brick"], rx=10),
        _text(x0+cw/2, y0+330, "4 Odd-Degree Vertices", 12, PAL["brick"], "700", "middle"),
        _text(x0+cw/2, y0+352, "deg = (5, 3, 3, 3)  •  7 edges", 11, PAL["ink2"], "700", "middle", mono=True),
        _text(x0+cw/2, y0+374, "Euler proved: >2 odd vertices", 11, PAL["ink2"], "400", "middle"),
        _text(x0+cw/2, y0+390, "⇒ NO Eulerian Trail or Circuit", 11, PAL["brick"], "700", "middle"),
    ])

    # Panel 2: Eulerian Circuit (Bowtie: 2 triangles sharing vertex 3)
    x0 = xs[1]
    parts.append(_card(x0, y0, cw, ch, "2. Eulerian Circuit", "moss"))
    ep = {
        1: (x0+56, y0+110), 2: (x0+56, y0+242),
        3: (x0+143, y0+176),
        4: (x0+230, y0+110), 5: (x0+230, y0+242),
    }
    e_edges = [(1, 2, "1"), (2, 3, "2"), (3, 4, "3"), (4, 5, "4"), (5, 3, "5"), (3, 1, "6")]
    for u, v, lb in e_edges:
        parts.append(graph_edge(ep[u][0], ep[u][1], ep[v][0], ep[v][1], lb, PAL["moss"], 2.3, True, 17, label_offset=13))
    for k, (px, py) in ep.items():
        parts.append(_node(px, py, str(k), 17, PAL["moss_bg"], PAL["moss"], PAL["moss"]))
    parts.extend([
        _text(ep[3][0], ep[3][1]-30, "deg=4", 11, PAL["moss"], "700", "middle", mono=True),
        _text(ep[1][0], ep[1][1]-26, "d=2", 10.5, PAL["muted"], "700", "middle", mono=True),
        _text(ep[4][0], ep[4][1]-26, "d=2", 10.5, PAL["muted"], "700", "middle", mono=True),
        rect_box(x0+16, y0+308, cw-32, 90, "", "", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], rx=10),
        _text(x0+cw/2, y0+330, "Every EDGE Exactly Once", 12, PAL["moss"], "700", "middle"),
        _text(x0+cw/2, y0+352, "1 → 2 → 3 → 4 → 5 → 3 → 1", 11.5, PAL["ink"], "700", "middle", mono=True),
        _text(x0+cw/2, y0+374, "All degrees EVEN (2,2,4,2,2)", 11, PAL["ink2"], "400", "middle"),
        _text(x0+cw/2, y0+390, "Repeats v₃ ⇒ NOT Hamiltonian", 11, PAL["clay"], "700", "middle"),
    ])

    # Panel 3: Hamiltonian Cycle (C5 + chord (1,3))
    x0 = xs[2]
    parts.append(_card(x0, y0, cw, ch, "3. Hamiltonian Cycle", "ochre"))
    hp = [
        (x0 + cw/2 + 74 * math.cos(math.radians(-90 + i * 72)),
         y0 + 180 + 74 * math.sin(math.radians(-90 + i * 72)))
        for i in range(5)
    ]
    # Unused chord (1,3) dashed
    parts.append(graph_edge(hp[0][0], hp[0][1], hp[2][0], hp[2][1], "skip", PAL["muted"], 1.7, False, 17, dashed=True, label_offset=14))
    for i in range(5):
        j = (i + 1) % 5
        parts.append(graph_edge(hp[i][0], hp[i][1], hp[j][0], hp[j][1], "", PAL["ochre"], 2.8, True, 17))
    for i, (px, py) in enumerate(hp):
        parts.append(_node(px, py, str(i+1), 17, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"]))
    parts.extend([
        rect_box(x0+16, y0+308, cw-32, 90, "", "", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], rx=10),
        _text(x0+cw/2, y0+330, "Every VERTEX Exactly Once", 12, PAL["ochre"], "700", "middle"),
        _text(x0+cw/2, y0+352, "1 → 2 → 3 → 4 → 5 → 1", 11.5, PAL["ink"], "700", "middle", mono=True),
        _text(x0+cw/2, y0+374, "Skips chord (1,3) — allowed!", 11, PAL["ink2"], "400", "middle"),
        _text(x0+cw/2, y0+390, "deg(1)=deg(3)=3 ⇒ NOT Eulerian", 10.5, PAL["clay"], "700", "middle"),
    ])

    svg = wrap_svg(
        "MTH-2.5",
        "Königsberg Bridges, Eulerian Circuits & Hamiltonian Cycles",
        "Contrasting edge-traversal (Euler) vs vertex-traversal (Hamilton) conditions",
        "\n  ".join(parts),
    )
    return _meta(
        "math-euler-hamilton-konigsberg",
        "sub-math-u2",
        "MTH-2.5",
        "Königsberg Bridges, Eulerian Circuits & Hamiltonian Cycles",
        "Three-panel visual contrasting the 4-odd-vertex Königsberg multigraph, an Eulerian circuit (all even degrees), and a Hamiltonian cycle.",
        ["eulerian", "hamiltonian", "konigsberg", "traversability"],
        svg,
    )


def _d15_trees_properties() -> dict:
    parts = [
        # Top-left: Forest vs Tree
        _card(32, 98, 290, 224, "1. Forest (k = 2 Trees)", "slate"),
        # Tree 1 (3 nodes)
        graph_edge(98, 166, 68, 226, "", PAL["slate"], 2.1, False, 14),
        graph_edge(98, 166, 128, 226, "", PAL["slate"], 2.1, False, 14),
        _node(98, 166, "a", 14, PAL["slate_bg"], PAL["slate"], PAL["slate"], 11),
        _node(68, 226, "b", 14, PAL["card"], PAL["slate"], PAL["slate"], 11),
        _node(128, 226, "c", 14, PAL["card"], PAL["slate"], PAL["slate"], 11),
        # Tree 2 (3 nodes)
        graph_edge(232, 166, 202, 226, "", PAL["moss"], 2.1, False, 14),
        graph_edge(232, 166, 262, 226, "", PAL["moss"], 2.1, False, 14),
        _node(232, 166, "d", 14, PAL["moss_bg"], PAL["moss"], PAL["moss"], 11),
        _node(202, 226, "e", 14, PAL["card"], PAL["moss"], PAL["moss"], 11),
        _node(262, 226, "f", 14, PAL["card"], PAL["moss"], PAL["moss"], 11),
        _text(177, 274, "Acyclic, disconnected (k = 2)", 11.5, PAL["ink2"], "700", "middle"),
        _pill(177, 300, "|E| = n − k = 6 − 2 = 4", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=206, h=22, font_size=11),

        # Top-right: Rooted Binary Tree with anatomy labels
        _card(340, 98, 588, 224, "2. Rooted Tree Anatomy  (|V| = n = 7, |E| = n − 1 = 6, Height h = 2)", "moss"),
        # Level guide lines
        f'<line x1="360" y1="158" x2="770" y2="158" stroke="{PAL["border"]}" stroke-dasharray="4,4"/>',
        f'<line x1="360" y1="220" x2="770" y2="220" stroke="{PAL["border"]}" stroke-dasharray="4,4"/>',
        f'<line x1="360" y1="282" x2="770" y2="282" stroke="{PAL["border"]}" stroke-dasharray="4,4"/>',
        _text(366, 154, "Level 0", 10.5, PAL["muted"], "700", mono=True),
        _text(366, 216, "Level 1", 10.5, PAL["muted"], "700", mono=True),
        _text(366, 278, "Level 2", 10.5, PAL["muted"], "700", mono=True),
        # Edges
        graph_edge(560, 158, 476, 220, "", PAL["moss"], 2.2, False, 16),
        graph_edge(560, 158, 644, 220, "", PAL["moss"], 2.2, False, 16),
        graph_edge(476, 220, 434, 282, "", PAL["moss"], 2.2, False, 16),
        graph_edge(476, 220, 518, 282, "", PAL["moss"], 2.2, False, 16),
        graph_edge(644, 220, 602, 282, "", PAL["moss"], 2.2, False, 16),
        graph_edge(644, 220, 686, 282, "", PAL["moss"], 2.2, False, 16),
        # Nodes
        _node(560, 158, "R", 16, PAL["clay_bg"], PAL["clay"], PAL["clay"], 12),
        _node(476, 220, "I₁", 16, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 11),
        _node(644, 220, "I₂", 16, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 11),
        _node(434, 282, "L₁", 16, PAL["moss_bg"], PAL["moss"], PAL["moss"], 11),
        _node(518, 282, "L₂", 16, PAL["moss_bg"], PAL["moss"], PAL["moss"], 11),
        _node(602, 282, "L₃", 16, PAL["moss_bg"], PAL["moss"], PAL["moss"], 11),
        _node(686, 282, "L₄", 16, PAL["moss_bg"], PAL["moss"], PAL["moss"], 11),
        # Right legend inside card
        _pill(842, 158, "Root (depth 0)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=134, h=22, font_size=10.5),
        _pill(842, 220, "Internal nodes", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=134, h=22, font_size=10.5),
        _pill(842, 282, "Leaves (deg=1)", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=134, h=22, font_size=10.5),

        # Bottom-left: Full Binary Tree (0 or 2 children)
        _card(32, 338, 288, 174, "3. Full Binary Tree", "ochre"),
        graph_edge(176, 388, 126, 430, "", PAL["ochre"], 2.0, False, 12),
        graph_edge(176, 388, 226, 430, "", PAL["ochre"], 2.0, False, 12),
        graph_edge(126, 430, 96, 472, "", PAL["ochre"], 2.0, False, 12),
        graph_edge(126, 430, 156, 472, "", PAL["ochre"], 2.0, False, 12),
        _node(176, 388, "1", 12, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 10),
        _node(126, 430, "2", 12, PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 10),
        _node(226, 430, "3", 12, PAL["card"], PAL["ochre"], PAL["ochre"], 10),
        _node(96, 472, "4", 12, PAL["card"], PAL["ochre"], PAL["ochre"], 10),
        _node(156, 472, "5", 12, PAL["card"], PAL["ochre"], PAL["ochre"], 10),
        _text(176, 502, "Every node has 0 or 2 children", 11, PAL["ochre"], "700", "middle"),

        # Bottom-mid: Complete Binary Tree (filled left-to-right)
        _card(338, 338, 288, 174, "4. Complete Binary Tree", "clay"),
        graph_edge(482, 388, 424, 430, "", PAL["clay"], 2.0, False, 12),
        graph_edge(482, 388, 540, 430, "", PAL["clay"], 2.0, False, 12),
        graph_edge(424, 430, 392, 472, "", PAL["clay"], 2.0, False, 12),
        graph_edge(424, 430, 456, 472, "", PAL["clay"], 2.0, False, 12),
        graph_edge(540, 430, 508, 472, "", PAL["clay"], 2.0, False, 12),
        _node(482, 388, "1", 12, PAL["clay_bg"], PAL["clay"], PAL["clay"], 10),
        _node(424, 430, "2", 12, PAL["clay_bg"], PAL["clay"], PAL["clay"], 10),
        _node(540, 430, "3", 12, PAL["clay_bg"], PAL["clay"], PAL["clay"], 10),
        _node(392, 472, "4", 12, PAL["card"], PAL["clay"], PAL["clay"], 10),
        _node(456, 472, "5", 12, PAL["card"], PAL["clay"], PAL["clay"], 10),
        _node(508, 472, "6", 12, PAL["card"], PAL["clay"], PAL["clay"], 10),
        _text(482, 502, "Levels full; last filled left→right", 11, PAL["clay"], "700", "middle"),

        # Bottom-right: Tree Equivalent Conditions
        _card(644, 338, 284, 174, "5. Tree Identities (n nodes)", "rail"),
        _text(660, 390, "• Connected & Acyclic", 11.5, PAL["ink"], "700"),
        _text(660, 414, "• Exactly |E| = n − 1 edges", 11.5, PAL["moss"], "700", mono=True),
        _text(660, 438, "• Unique simple path u ↔ v", 11.5, PAL["ink2"]),
        _text(660, 462, "• Max nodes at level l: 2ˡ", 11.5, PAL["slate"], "700", mono=True),
        _text(660, 486, "• Max total (height h): 2ʰ⁺¹−1", 11.5, PAL["slate"], "700", mono=True),
    ]
    svg = wrap_svg(
        "MTH-2.6",
        "Trees, Forests & Binary Tree Classifications",
        "Structural anatomy of forests, rooted trees, full/complete binary trees, and n−1 edge identities",
        "\n  ".join(parts),
    )
    return _meta(
        "math-trees-properties",
        "sub-math-u2",
        "MTH-2.6",
        "Trees, Forests & Binary Tree Classifications",
        "Contrasts a disconnected forest with a rooted tree (root, internal nodes, leaves, levels, height h) plus Full and Complete binary trees.",
        ["trees", "forest", "binary-tree", "full-binary-tree", "complete-binary-tree"],
        svg,
    )


def _d16_tree_traversals() -> dict:
    # 7-node Binary Tree: A(root), B, C, D, E, F, G
    pts = {
        "A": (254, 178),
        "B": (150, 272), "C": (358, 272),
        "D": (96, 376), "E": (204, 376), "F": (304, 376), "G": (412, 376),
    }
    edges = [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F"), ("C", "G")]

    # Traversal order numbers per node: (Pre, In, Post)
    orders = {
        "A": (1, 4, 7),
        "B": (2, 2, 3),
        "C": (5, 6, 6),
        "D": (3, 1, 1),
        "E": (4, 3, 2),
        "F": (6, 5, 4),
        "G": (7, 7, 5),
    }

    parts = [
        _card(32, 98, 444, 414, "7-Node Binary Tree with Visit-Order Badges", "moss"),
    ]
    for u, v in edges:
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], "", PAL["ink2"], 2.3, False, 21))
    for k, (cx, cy) in pts.items():
        parts.append(_node(cx, cy, k, 21, PAL["card"], PAL["moss"], PAL["ink"], 14))
        pre, ino, pos = orders[k]
        # 3 small order badges: Pre (moss, left), In (clay, bottom), Post (slate, right)
        parts.append(f'<circle cx="{cx-26}" cy="{cy-14}" r="10" fill="{PAL["moss"]}"/><text x="{cx-26}" y="{cy-10.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#FFF">{pre}</text>')
        parts.append(f'<circle cx="{cx}" cy="{cy+31}" r="10" fill="{PAL["clay"]}"/><text x="{cx}" y="{cy+34.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#FFF">{ino}</text>')
        parts.append(f'<circle cx="{cx+26}" cy="{cy-14}" r="10" fill="{PAL["slate"]}"/><text x="{cx+26}" y="{cy-10.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#FFF">{pos}</text>')

    # Badge legend inside left card
    parts.extend([
        _pill(116, 468, "● Moss = Preorder", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=132, h=24, font_size=10.5),
        _pill(254, 468, "● Clay = Inorder", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=126, h=24, font_size=10.5),
        _pill(390, 468, "● Slate = Postorder", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=134, h=24, font_size=10.5),
    ])

    # Right side: 3 detailed traversal cards
    def seq_row(x0, y0, seq, bg, bd, col):
        out = []
        for i, ch in enumerate(seq):
            cx = x0 + i * 56
            out.append(_pill(cx, y0, ch, bg, bd, col, w=36, h=28, font_size=13))
            if i < len(seq) - 1:
                out.append(arrow(cx + 19, y0, cx + 36, y0, col, "arr-moss" if col == PAL["moss"] else ("arr-clay" if col == PAL["clay"] else "arr-slate"), width=1.6))
        return "\n  ".join(out)

    parts.extend([
        _card(496, 98, 432, 126, "1. Preorder  (Root → Left → Right  |  N L R)", "moss"),
        seq_row(544, 166, ["A", "B", "D", "E", "C", "F", "G"], PAL["moss_bg"], PAL["moss_bd"], PAL["moss"]),
        _text(514, 208, "Use: Clone/serialize tree, prefix expressions (Polish notation).", 11, PAL["muted"]),

        _card(496, 242, 432, 126, "2. Inorder  (Left → Root → Right  |  L N R)", "clay"),
        seq_row(544, 310, ["D", "B", "E", "A", "F", "C", "G"], PAL["clay_bg"], PAL["clay_bd"], PAL["clay"]),
        _text(514, 352, "Use: Returns keys in SORTED order for Binary Search Trees (BST).", 11, PAL["muted"]),

        _card(496, 386, 432, 126, "3. Postorder  (Left → Right → Root  |  L R N)", "slate"),
        seq_row(544, 454, ["D", "E", "B", "F", "G", "C", "A"], PAL["slate_bg"], PAL["slate_bd"], PAL["slate"]),
        _text(514, 496, "Use: Safe tree deletion, postfix (RPN) evaluation, folder sizes.", 11, PAL["muted"]),
    ])

    svg = wrap_svg(
        "MTH-2.7",
        "Binary Tree Traversals: Preorder, Inorder & Postorder",
        "Visit-order badges on a 7-node binary tree showing NLR, LNR, and LRN recursive sequences",
        "\n  ".join(parts),
    )
    return _meta(
        "math-tree-traversals",
        "sub-math-u2",
        "MTH-2.7",
        "Binary Tree Traversals: Preorder, Inorder & Postorder",
        "Maps Preorder (NLR), Inorder (LNR), and Postorder (LRN) traversal orders directly onto a 7-node binary tree with practical CS applications.",
        ["tree-traversal", "preorder", "inorder", "postorder", "binary-tree"],
        svg,
    )


# ===========================================================================
# UNIT 3 DIAGRAMS (MTH-3.1 .. MTH-3.5)
# ===========================================================================

def _d17_unit3_map() -> dict:
    parts = [
        rect_box(240, 102, 480, 48, "UNIT 3: GRAPH ALGORITHMS & OPTIMIZATION", "MTH-115-T • Systematic Traversal, Minimum Spanning Trees & Shortest Paths", PAL["clay_bg"], PAL["clay"], PAL["clay"], rx=12, title_size=14),

        # 3 Algorithm Family Cards
        _card(36, 182, 276, 152, "1. Graph Traversal", "moss"),
        _text(52, 232, "• BFS — FIFO Queue, level-by-level", 11.5, PAL["ink"], "700"),
        _text(52, 254, "  Finds unweighted shortest path", 11, PAL["muted"]),
        _text(52, 278, "• DFS — LIFO Stack / Recursion", 11.5, PAL["ink"], "700"),
        _text(52, 300, "  Cycle detect, topo sort, bridges", 11, PAL["muted"]),

        _card(342, 182, 276, 152, "2. Minimum Spanning Tree", "ochre"),
        _text(358, 232, "• Kruskal — Sort all edges globally", 11.5, PAL["ink"], "700"),
        _text(358, 254, "  Union-Find skips cycle edges", 11, PAL["muted"]),
        _text(358, 278, "• Prim — Grow tree from start root", 11.5, PAL["ink"], "700"),
        _text(358, 300, "  Min-Heap picks cheapest cut edge", 11, PAL["muted"]),

        _card(648, 182, 276, 152, "3. Single-Source Shortest", "clay"),
        _text(664, 232, "• Dijkstra — Greedy relaxation", 11.5, PAL["ink"], "700"),
        _text(664, 254, "  d[v] = min(d[v], d[u] + w(u,v))", 11, PAL["clay"], "700", mono=True),
        _text(664, 278, "• Constraint: Weights w ≥ 0 ONLY", 11.5, PAL["brick"], "700"),
        _text(664, 300, "  Negative edges need Bellman-Ford", 11, PAL["muted"]),

        arrow(356, 150, 174, 180, PAL["moss"], "arr-moss", width=1.8),
        arrow(480, 150, 480, 180, PAL["ochre"], "arr", width=1.8),
        arrow(604, 150, 786, 180, PAL["clay"], "arr-clay", width=1.8),
        arrow(312, 258, 340, 258, PAL["ink2"], "arr", width=1.8),
        arrow(618, 258, 646, 258, PAL["ink2"], "arr", width=1.8),

        # Bottom Complexity Comparison Table
        _colored_table(
            36, 354, [130, 165, 195, 195, 203],
            ["Algorithm", "Data Structure", "Time Complexity", "Weights Allowed", "Output / Goal"],
            [
                ["BFS", "FIFO Queue", "O(V + E)", "Unweighted", "Min-hop tree / Layers"],
                ["DFS", "Stack / Recursion", "O(V + E)", "Any", "Spanning forest / Cycles"],
                ["Kruskal MST", "Sort + Union-Find", "O(E log E)", "Any real w", "Global min spanning tree"],
                ["Prim MST", "Min-Heap (PQ)", "O((V+E) log V)", "Any real w", "Root-grown MST"],
                ["Dijkstra", "Min-Heap (PQ)", "O((V+E) log V)", "Non-negative (w≥0)", "Shortest-path tree"],
            ],
            row_h=26, header_fill=PAL["slate_bg"], header_ink=PAL["slate"],
            row_fills=[PAL["moss_bg"], None, PAL["ochre_bg"], None, PAL["clay_bg"]],
            font_size=10.5,
        ),
    ]
    svg = wrap_svg(
        "MTH-3.1",
        "Unit 3 Concept Map: Graph Algorithms & Complexity",
        "Unified reference covering BFS/DFS traversals, Kruskal/Prim MST, and Dijkstra's algorithm",
        "\n  ".join(parts),
    )
    return _meta(
        "math-unit3-map",
        "sub-math-u3",
        "MTH-3.1",
        "Unit 3 Concept Map: Graph Algorithms & Complexity",
        "Summarizes BFS, DFS, Kruskal, Prim, and Dijkstra algorithms with their backing data structures, weight constraints, and Big-O complexities.",
        ["unit3", "concept-map", "algorithms", "mst", "dijkstra", "complexity"],
        svg,
    )


def _d18_kruskal_mst_trace() -> dict:
    # 6-vertex graph A..F, 8 edges sorted:
    # (A,B)=1 ✓, (C,D)=2 ✓, (B,C)=3 ✓, (A,C)=4 ✗, (D,E)=5 ✓, (B,D)=6 ✗, (E,F)=7 ✓, (C,F)=8 —
    pts = {
        "A": (92, 200),
        "B": (222, 162),
        "C": (222, 324),
        "D": (346, 200),
        "E": (438, 286),
        "F": (346, 386),
    }
    mst_edges = [("A", "B", "1"), ("C", "D", "2"), ("B", "C", "3"), ("D", "E", "5"), ("E", "F", "7")]
    rej_edges = [("A", "C", "4"), ("B", "D", "6"), ("C", "F", "8")]

    parts = [
        _card(32, 98, 456, 414, "Weighted Graph G  (Accepted MST vs Rejected)", "moss"),
    ]
    # Draw rejected edges dashed in brick first
    for u, v, w in rej_edges:
        off = -14 if u == "A" else (14 if u == "B" else 14)
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], w, PAL["brick"], 2.0, False, 19, dashed=True, label_offset=off))
    # Draw accepted MST edges thick moss
    for u, v, w in mst_edges:
        off = -14 if (u, v) in (("A", "B"), ("D", "E")) else 14
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], w, PAL["moss"], 3.4, False, 19, label_offset=off))
    for k, (px, py) in pts.items():
        parts.append(_node(px, py, k, 19, PAL["moss_bg"], PAL["moss"], PAL["moss"]))

    parts.extend([
        _pill(148, 444, "━━ Moss = Accepted MST", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=186, h=24, font_size=10.5),
        _pill(358, 444, "╌╌ Brick = Cycle Rejected", PAL["brick_bg"], "#E4B4B1", PAL["brick"], w=196, h=24, font_size=10.5),
        rect_box(50, 466, 420, 34, "Total MST Weight = 1 + 2 + 3 + 5 + 7 = 18  (|E| = 5 = n−1)", "", PAL["moss_bg"], PAL["moss"], PAL["moss"], rx=8, title_size=11.5, mono=True),
    ])

    # Right side: Sorted edge trace table
    rows = [
        ["1", "(A, B)", "1", "ACCEPT", "Tree #1"],
        ["2", "(C, D)", "2", "ACCEPT", "Tree #2"],
        ["3", "(B, C)", "3", "ACCEPT", "Merge {A,B,C,D}"],
        ["4", "(A, C)", "4", "REJECT", "Cycle A-B-C"],
        ["5", "(D, E)", "5", "ACCEPT", "Add E"],
        ["6", "(B, D)", "6", "REJECT", "Cycle B-C-D"],
        ["7", "(E, F)", "7", "ACCEPT", "5 edges: STOP!"],
        ["8", "(C, F)", "8", "SKIP", "MST complete"],
    ]
    rfills = [
        PAL["moss_bg"], PAL["moss_bg"], PAL["moss_bg"], PAL["brick_bg"],
        PAL["moss_bg"], PAL["brick_bg"], PAL["moss_bg"], PAL["rail"],
    ]
    rinks = [
        PAL["moss"], PAL["moss"], PAL["moss"], PAL["brick"],
        PAL["moss"], PAL["brick"], PAL["moss"], PAL["muted"],
    ]

    parts.extend([
        _card(508, 98, 420, 414, "Kruskal Sorted Edge Table (Union-Find)", "slate"),
        _colored_table(
            524, 144, [42, 66, 44, 78, 158],
            ["#", "Edge", "Wt", "Action", "Disjoint-Set Status"],
            rows, row_h=34, header_fill=PAL["slate_bg"], header_ink=PAL["slate"],
            row_fills=rfills, row_inks=rinks, font_size=10.5,
        ),
        _text(718, 496, "Greedy invariant: always test globally lightest unused edge.", 11.5, PAL["muted"], "700", "middle"),
    ])

    svg = wrap_svg(
        "MTH-3.2",
        "Kruskal's Minimum Spanning Tree (MST) Trace",
        "Sorting edges by ascending weight and accepting safe edges while rejecting cycle-forming ones",
        "\n  ".join(parts),
    )
    return _meta(
        "math-kruskal-mst-trace",
        "sub-math-u3",
        "MTH-3.2",
        "Kruskal's Minimum Spanning Tree (MST) Trace",
        "Traces Kruskal's algorithm on a 6-vertex weighted graph with Moss green MST edges, Brick red cycle rejections, and total weight 18.",
        ["kruskal", "mst", "union-find", "greedy", "cycle-detection"],
        svg,
    )


def _d19_prim_mst_trace() -> dict:
    # 6-vertex graph A..F; Start at A
    # Edges: (A,B)=2*, (A,D)=6, (B,C)=3*, (B,D)=4*, (B,E)=7, (C,E)=5*, (C,F)=8, (D,E)=9, (E,F)=1*
    # Prim sequence: 1:(A,B)=2, 2:(B,C)=3, 3:(B,D)=4, 4:(C,E)=5, 5:(E,F)=1 -> Total = 15
    pts = {
        "A": (92, 214),
        "B": (222, 166),
        "C": (358, 166),
        "D": (164, 344),
        "E": (306, 344),
        "F": (438, 256),
    }
    mst = [("A", "B", "2", "#1"), ("B", "C", "3", "#2"), ("B", "D", "4", "#3"), ("C", "E", "5", "#4"), ("E", "F", "1", "#5")]
    non_mst = [("A", "D", "6"), ("B", "E", "7"), ("C", "F", "8"), ("D", "E", "9")]

    parts = [
        _card(32, 98, 456, 414, "Prim's Tree Growth from Start Vertex A", "ochre"),
        # Frontier dashed ring around early cut {A, B, C}
        f'<ellipse cx="225" cy="186" rx="180" ry="72" fill="{PAL["ochre_bg"]}" opacity="0.55" stroke="{PAL["ochre"]}" stroke-dasharray="6,4" stroke-width="1.5"/>',
        _text(225, 134, "Frontier Cut after Step 2: {A, B, C}", 10.5, PAL["ochre"], "700", "middle", mono=True),
    ]
    for u, v, w in non_mst:
        off = 15 if (u, v) in (("A", "D"), ("D", "E")) else -14
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], w, PAL["muted"], 1.8, False, 19, dashed=True, label_offset=off))
    for u, v, w, stp in mst:
        off = -14 if (u, v) in (("A", "B"), ("B", "C")) else 15
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], f"{w}", PAL["moss"], 3.4, False, 19, label_offset=off))
    for k, (px, py) in pts.items():
        if k == "A":
            parts.append(_node(px, py, "A", 20, PAL["clay_bg"], PAL["clay"], PAL["clay"]))
        else:
            parts.append(_node(px, py, k, 19, PAL["moss_bg"], PAL["moss"], PAL["moss"]))
    parts.append(_pill(92, 250, "START", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=54, h=18, font_size=9.5))

    parts.extend([
        rect_box(50, 412, 420, 40, "Notice Step 5 picks weight 1 LAST!", "Prim only sees cut edges touching Visited — unlike Kruskal's global sort.", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], rx=8, title_size=11.5),
        rect_box(50, 462, 420, 36, "Total MST Weight = 2 + 3 + 4 + 5 + 1 = 15", "", PAL["moss_bg"], PAL["moss"], PAL["moss"], rx=8, title_size=12, mono=True),
    ])

    # Right: Step-by-step Frontier Cut Table
    rows = [
        ["Init", "{A}", "(A,B)=2, (A,D)=6", "—"],
        ["1", "{A, B}", "(B,C)=3, (B,D)=4, (A,D)=6", "(A,B)=2"],
        ["2", "{A,B,C}", "(B,D)=4, (C,E)=5, (C,F)=8", "(B,C)=3"],
        ["3", "{A,B,C,D}", "(C,E)=5, (B,E)=7, (D,E)=9", "(B,D)=4"],
        ["4", "{A..E}", "(E,F)=1, (C,F)=8", "(C,E)=5"],
        ["5", "{A..F}", "All 6 vertices spanned!", "(E,F)=1"],
    ]
    rfills = [PAL["rail"], None, PAL["ochre_bg"], None, None, PAL["moss_bg"]]
    rinks = [PAL["muted"], PAL["ink"], PAL["ochre"], PAL["ink"], PAL["ink"], PAL["moss"]]

    parts.extend([
        _card(508, 98, 420, 414, "Prim's Step-by-Step Frontier Cut Table", "moss"),
        _colored_table(
            524, 144, [44, 86, 178, 80],
            ["Step", "Visited", "Min Cut Candidates", "Picked"],
            rows, row_h=42, header_fill=PAL["moss_bg"], header_ink=PAL["moss"],
            row_fills=rfills, row_inks=rinks, font_size=10,
        ),
        _text(718, 494, "Cut Property: lightest edge across (Visited, Unvisited) is MST-safe.", 10.5, PAL["muted"], "700", "middle"),
    ])

    svg = wrap_svg(
        "MTH-3.3",
        "Prim's Minimum Spanning Tree (MST) Trace",
        "Growing a single spanning tree from root A by greedily selecting the minimum-weight frontier edge",
        "\n  ".join(parts),
    )
    return _meta(
        "math-prim-mst-trace",
        "sub-math-u3",
        "MTH-3.3",
        "Prim's Minimum Spanning Tree (MST) Trace",
        "Step-by-step Prim's MST construction starting at vertex A, highlighting the frontier cut and total optimal MST weight of 15.",
        ["prim", "mst", "cut-property", "greedy", "priority-queue"],
        svg,
    )


def _d20_dijkstra_trace() -> dict:
    # 5-vertex digraph: S->A(4), S->B(2), B->A(1), B->C(5), B->D(8), A->C(2), C->D(2)
    # Shortest tree: S->B(2), B->A(1)->d=3, A->C(2)->d=5, C->D(2)->d=7
    pts = {
        "S": (86, 286),
        "A": (218, 186),
        "B": (218, 386),
        "C": (356, 186),
        "D": (438, 316),
    }
    sp_edges = [("S", "B", "2"), ("B", "A", "1"), ("A", "C", "2"), ("C", "D", "2")]
    other_edges = [("S", "A", "4"), ("B", "C", "5"), ("B", "D", "8")]
    badges = {"S": "d=0", "B": "d=2", "A": "d=3", "C": "d=5", "D": "d=7"}

    parts = [
        _card(32, 98, 464, 414, "Finalized Shortest-Path Tree from Source S", "clay"),
    ]
    for u, v, w in other_edges:
        off = -14 if (u, v) == ("S", "A") else 14
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], w, PAL["muted"], 1.8, True, 20, dashed=True, label_offset=off))
    for u, v, w in sp_edges:
        off = 15 if (u, v) in (("S", "B"), ("C", "D")) else (-15 if (u, v) == ("A", "C") else -16)
        parts.append(graph_edge(pts[u][0], pts[u][1], pts[v][0], pts[v][1], w, PAL["moss"], 3.2, True, 20, label_offset=off))

    for k, (px, py) in pts.items():
        if k == "S":
            parts.append(_node(px, py, k, 20, PAL["clay_bg"], PAL["clay"], PAL["clay"]))
        else:
            parts.append(_node(px, py, k, 20, PAL["moss_bg"], PAL["moss"], PAL["moss"]))
        dy = -32 if k in ("A", "C", "S") else 34
        parts.append(_pill(px, py + dy, badges[k], PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=48, h=19, font_size=10.5))

    parts.append(
        rect_box(48, 444, 432, 52, "Relaxation Rule: if d[u] + w(u,v) < d[v], update d[v]", "Key updates: d[A] 4→3 (via B)  •  d[C] 7→5 (via A)  •  d[D] 10→7 (via C)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], rx=9, title_size=11.5, mono=True)
    )

    # Right: Iteration table
    rows = [
        ["Init", "—", "0", "∞", "∞", "∞", "∞"],
        ["1", "S (0)", "0*", "4", "2", "∞", "∞"],
        ["2", "B (2)", "0*", "3 ↓", "2*", "7", "10"],
        ["3", "A (3)", "0*", "3*", "2*", "5 ↓", "10"],
        ["4", "C (5)", "0*", "3*", "2*", "5*", "7 ↓"],
        ["5", "D (7)", "0*", "3*", "2*", "5*", "7*"],
    ]
    rfills = [PAL["rail"], None, PAL["ochre_bg"], PAL["ochre_bg"], PAL["ochre_bg"], PAL["moss_bg"]]
    rinks = [PAL["muted"], PAL["ink"], PAL["ink"], PAL["ink"], PAL["ink"], PAL["moss"]]

    parts.extend([
        _card(514, 98, 414, 414, "Dijkstra Distance Relaxation Table", "slate"),
        _colored_table(
            530, 144, [48, 66, 54, 54, 54, 54, 52],
            ["Iter", "Pop u", "d[S]", "d[A]", "d[B]", "d[C]", "d[D]"],
            rows, row_h=34, header_fill=PAL["slate_bg"], header_ink=PAL["slate"],
            row_fills=rfills, row_inks=rinks, font_size=10.5,
        ),
        _text(721, 404, "* = Finalized permanent distance   •   ↓ = Relaxed (improved)", 10.5, PAL["muted"], "700", "middle", mono=True),
        _card(530, 420, 382, 76, "Shortest Paths from S", "rail"),
        _text(721, 468, "S→B (2) • S→B→A (3) • S→B→A→C (5) • S→B→A→C→D (7)", 10, PAL["moss"], "700", "middle", mono=True),
    ])

    svg = wrap_svg(
        "MTH-3.4",
        "Dijkstra's Single-Source Shortest Path Algorithm",
        "Iterative edge relaxation (d[v] = min(d[v], d[u]+w)) building the shortest-path tree from S",
        "\n  ".join(parts),
    )
    return _meta(
        "math-dijkstra-trace",
        "sub-math-u3",
        "MTH-3.4",
        "Dijkstra's Single-Source Shortest Path Algorithm",
        "Visualizes Dijkstra's algorithm on a weighted digraph from source S with three distance relaxations and finalized shortest-path tree.",
        ["dijkstra", "shortest-path", "relaxation", "greedy", "graph-algorithms"],
        svg,
    )


def _d21_bfs_vs_dfs() -> dict:
    # Same 6-vertex graph: A-B, A-C, B-D, B-E, C-F, E-F
    # Left panel: BFS (Moss) — layers 0:{A}, 1:{B,C}, 2:{D,E,F}, order A->B->C->D->E->F
    # Right panel: DFS (Clay) — depth path A->B->D (backtrack) ->E->F->C, order A->B->D->E->F->C
    def g_pts(x_off):
        return {
            "A": (x_off + 216, 168),
            "B": (x_off + 122, 246),
            "C": (x_off + 310, 246),
            "D": (x_off + 64, 332),
            "E": (x_off + 186, 332),
            "F": (x_off + 310, 332),
        }

    lp = g_pts(32)
    rp = g_pts(494)
    all_e = [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F"), ("E", "F")]

    parts = [
        # Left Card: BFS
        _card(32, 98, 434, 414, "BFS — Breadth-First Search (FIFO Queue)", "moss"),
        # Layer bands
        f'<rect x="52" y="142" width="394" height="52" rx="10" fill="{PAL["moss_bg"]}" opacity="0.55"/>',
        f'<rect x="52" y="220" width="394" height="52" rx="10" fill="{PAL["slate_bg"]}" opacity="0.55"/>',
        f'<rect x="52" y="306" width="394" height="52" rx="10" fill="{PAL["ochre_bg"]}" opacity="0.55"/>',
        _text(436, 172, "L0", 11, PAL["moss"], "700", "end", mono=True),
        _text(436, 250, "L1", 11, PAL["slate"], "700", "end", mono=True),
        _text(436, 336, "L2", 11, PAL["ochre"], "700", "end", mono=True),
    ]
    bfs_tree = {("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F")}
    for u, v in all_e:
        in_t = (u, v) in bfs_tree
        parts.append(graph_edge(lp[u][0], lp[u][1], lp[v][0], lp[v][1], "", PAL["moss"] if in_t else PAL["muted"], 2.8 if in_t else 1.6, in_t, 18, dashed=not in_t))
    bfs_ord = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6}
    for k, (px, py) in lp.items():
        parts.append(_node(px, py, k, 18, PAL["card"], PAL["moss"], PAL["ink"], 13))
        parts.append(f'<circle cx="{px+17}" cy="{py-14}" r="9.5" fill="{PAL["moss"]}"/><text x="{px+17}" y="{py-10.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#FFF">{bfs_ord[k]}</text>')

    parts.extend([
        rect_box(50, 382, 398, 52, "FIFO Queue Trace", "[A] → [B,C] → [C,D,E] → [D,E,F] → [E,F] → [F] → []", PAL["rail"], PAL["border_strong"], PAL["ink"], rx=9, title_size=11.5, mono=True),
        _pill(249, 466, "Order: A → B → C → D → E → F", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=320, h=28, font_size=12),
        _text(249, 498, "Guarantees fewest-edge path (Layer k = distance k).", 11, PAL["muted"], "400", "middle"),
    ])

    # Right Card: DFS
    parts.append(_card(494, 98, 434, 414, "DFS — Depth-First Search (LIFO Stack)", "clay"))
    dfs_tree = [("A", "B"), ("B", "D"), ("B", "E"), ("E", "F"), ("F", "C")]
    # Non-tree edge (A,C) dashed
    parts.append(graph_edge(rp["A"][0], rp["A"][1], rp["C"][0], rp["C"][1], "back", PAL["muted"], 1.6, False, 18, dashed=True, label_offset=-14))
    for u, v in dfs_tree:
        parts.append(graph_edge(rp[u][0], rp[u][1], rp[v][0], rp[v][1], "", PAL["clay"], 2.8, True, 18))
    dfs_ord = {"A": 1, "B": 2, "D": 3, "E": 4, "F": 5, "C": 6}
    for k, (px, py) in rp.items():
        parts.append(_node(px, py, k, 18, PAL["card"], PAL["clay"], PAL["ink"], 13))
        parts.append(f'<circle cx="{px+17}" cy="{py-14}" r="9.5" fill="{PAL["clay"]}"/><text x="{px+17}" y="{py-10.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#FFF">{dfs_ord[k]}</text>')

    parts.extend([
        rect_box(512, 382, 398, 52, "Call Stack / Backtrack Trace", "A → B → D (pop) → E → F → C (reaches C at depth 5!)", PAL["rail"], PAL["border_strong"], PAL["ink"], rx=9, title_size=11.5, mono=True),
        _pill(711, 466, "Order: A → B → D → E → F → C", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=320, h=28, font_size=12),
        _text(711, 498, "Plunges deep first; ideal for cycle detection & topological sort.", 11, PAL["muted"], "400", "middle"),
    ])

    svg = wrap_svg(
        "MTH-3.5",
        "BFS vs DFS Side-by-Side Traversal Comparison",
        "Identical 6-vertex graph explored by level-order FIFO Queue (BFS) vs depth-first LIFO Stack (DFS)",
        "\n  ".join(parts),
    )
    return _meta(
        "math-bfs-vs-dfs",
        "sub-math-u3",
        "MTH-3.5",
        "BFS vs DFS Side-by-Side Traversal Comparison",
        "Compares Breadth-First Search (layer rings, FIFO queue) against Depth-First Search (deep path, backtrack, LIFO stack) on the exact same graph.",
        ["bfs", "dfs", "queue", "stack", "graph-traversal"],
        svg,
    )


# ===========================================================================
# UNIT 4 DIAGRAMS (MTH-4.1 .. MTH-4.3)
# ===========================================================================

def _d22_unit4_map() -> dict:
    parts = [
        rect_box(240, 102, 480, 48, "UNIT 4: GRAPH DATABASES, NEO4J & CYPHER", "MTH-115-T • From Relational JOIN Bottlenecks to Native Graph Queries", PAL["moss_bg"], PAL["moss"], PAL["moss"], rx=12, title_size=14),

        _card(36, 188, 204, 210, "1. RDBMS Pain Point", "brick"),
        _text(50, 240, "• Many-to-many tables", 11.5, PAL["brick"], "700"),
        _text(50, 264, "• Expensive multi-JOIN", 11.5, PAL["ink2"]),
        _text(50, 286, "• Global B-Tree lookups", 11.5, PAL["ink2"]),
        _text(50, 308, "• Rigid SQL schemas", 11.5, PAL["ink2"]),
        _text(50, 330, "• Slow 4+ hop queries", 11.5, PAL["ink2"]),
        _pill(138, 376, "O(log N) per hop", PAL["brick_bg"], "#E4B4B1", PAL["brick"], w=150),

        _card(262, 188, 204, 210, "2. Property Graph", "moss"),
        _text(276, 240, "• Nodes (:Label)", 11.5, PAL["moss"], "700", mono=True),
        _text(276, 264, "• Directed Typed Rels", 11.5, PAL["ink2"]),
        _text(276, 286, "• Key-Value Properties", 11.5, PAL["ink2"]),
        _text(276, 308, "• Schema-flexible", 11.5, PAL["ink2"]),
        _text(276, 330, "• Whiteboard = DB Model", 11.5, PAL["ink2"]),
        _pill(364, 376, "LPG Data Model", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=150),

        _card(488, 188, 204, 210, "3. Neo4j Engine", "slate"),
        _text(502, 240, "• Native Graph Storage", 11.5, PAL["slate"], "700"),
        _text(502, 264, "• Index-Free Adjacency", 11.5, PAL["ink2"]),
        _text(502, 286, "• Direct RAM pointers", 11.5, PAL["ink2"]),
        _text(502, 308, "• Full ACID transactions", 11.5, PAL["ink2"]),
        _text(502, 330, "• Fraud, Recs, Knowledge", 11.5, PAL["ink2"]),
        _pill(590, 376, "O(1) pointer hops", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=154),

        _card(714, 188, 210, 210, "4. Cypher (CQL)", "ochre"),
        _text(728, 240, "• ASCII-art patterns", 11.5, PAL["ochre"], "700"),
        _text(728, 264, "• CREATE / MERGE", 11.5, PAL["ink2"], mono=True),
        _text(728, 286, "• MATCH / WHERE", 11.5, PAL["ink2"], mono=True),
        _text(728, 308, "• RETURN / ORDER BY", 11.5, PAL["ink2"], mono=True),
        _text(728, 330, "• SET / DELETE / DETACH", 11.5, PAL["ink2"], mono=True),
        _pill(819, 376, "(a)-[:REL]->(b)", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=154),

        arrow(350, 150, 138, 186, PAL["brick"], "arr-clay", width=1.8),
        arrow(430, 150, 364, 186, PAL["moss"], "arr-moss", width=1.8),
        arrow(530, 150, 590, 186, PAL["slate"], "arr-slate", width=1.8),
        arrow(610, 150, 819, 186, PAL["ochre"], "arr", width=1.8),
        arrow(240, 293, 260, 293, PAL["ink2"], "arr", width=1.8),
        arrow(466, 293, 486, 293, PAL["ink2"], "arr", width=1.8),
        arrow(692, 293, 712, 293, PAL["ink2"], "arr", width=1.8),

        _card(36, 420, 888, 94, "Real-World Neo4j Domains (Why Graph Theory Powers Modern Tech)", "rail"),
        _pill(144, 478, "Social Recommendations", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=186, h=28, font_size=11.5, mono=False),
        _pill(362, 478, "Real-Time Fraud Rings", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=186, h=28, font_size=11.5, mono=False),
        _pill(582, 478, "Supply Chain Routing", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=186, h=28, font_size=11.5, mono=False),
        _pill(804, 478, "LLM Knowledge Graphs", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=194, h=28, font_size=11.5, mono=False),
    ]
    svg = wrap_svg(
        "MTH-4.1",
        "Unit 4 Concept Map: Graph Databases, Neo4j & Cypher",
        "Architecture journey from SQL JOIN bottlenecks to Labeled Property Graphs and Cypher CQL",
        "\n  ".join(parts),
    )
    return _meta(
        "math-unit4-map",
        "sub-math-u4",
        "MTH-4.1",
        "Unit 4 Concept Map: Graph Databases, Neo4j & Cypher",
        "Overview of Unit 4 connecting relational JOIN limits, the Labeled Property Graph model, Neo4j's Index-Free Adjacency, and Cypher queries.",
        ["unit4", "concept-map", "neo4j", "cypher", "graph-database"],
        svg,
    )


def _d23_rdbms_vs_neo4j() -> dict:
    parts = [
        # Left Panel: RDBMS Multi-JOIN
        _card(32, 98, 434, 414, "RDBMS: Normalized Tables + Expensive JOINs", "brick"),
        _text(50, 146, "Query: Find courses taken by friends of Aarav", 11.5, PAL["ink"], "700"),
        # Table 1: Students
        _colored_table(
            48, 160, [48, 86],
            ["sid", "name"],
            [["1", "Aarav"], ["2", "Diya"]],
            row_h=24, header_fill=PAL["brick_bg"], header_ink=PAL["brick"], font_size=10,
        ),
        # Table 2: Enrolled (Junction)
        _colored_table(
            204, 160, [54, 62],
            ["sid", "cid"],
            [["1", "C15"], ["2", "C15"]],
            row_h=24, header_fill=PAL["ochre_bg"], header_ink=PAL["ochre"], font_size=10,
        ),
        # Table 3: Courses
        _colored_table(
            340, 160, [46, 66],
            ["cid", "code"],
            [["C15", "MTH115"], ["C12", "CS112"]],
            row_h=24, header_fill=PAL["slate_bg"], header_ink=PAL["slate"], font_size=10,
        ),
        # JOIN arrows
        arrow(182, 196, 202, 196, PAL["brick"], "arr-clay", "JOIN", 0, -10, width=2),
        arrow(320, 196, 338, 196, PAL["brick"], "arr-clay", "JOIN", 0, -10, width=2),

        # Friends self-join table below
        _colored_table(
            132, 260, [74, 74],
            ["sid_a", "sid_b"],
            [["1", "2"], ["2", "3"]],
            row_h=24, header_fill=PAL["brick_bg"], header_ink=PAL["brick"], font_size=10,
        ),
        arrow(115, 232, 145, 258, PAL["brick"], "arr-clay", "Self-JOIN", -26, 6, dashed=True, width=1.8),
        arrow(260, 258, 260, 234, PAL["brick"], "arr-clay", "B-Tree", 30, 0, dashed=True, width=1.8),

        rect_box(48, 352, 400, 88, "", "", PAL["brick_bg"], "#E4B4B1", PAL["ink"], rx=10),
        _text(64, 376, "SELECT c.code FROM Students s", 10.5, PAL["brick"], "700", mono=True),
        _text(64, 396, "  JOIN Friends f ON s.sid = f.sid_a", 10.5, PAL["ink2"], "700", mono=True),
        _text(64, 416, "  JOIN Enrolled e ON f.sid_b = e.sid", 10.5, PAL["ink2"], "700", mono=True),
        _text(64, 434, "  JOIN Courses c ON e.cid = c.cid;", 10.5, PAL["ink2"], "700", mono=True),
        _pill(249, 476, "Cost grows exponentially with hops & table size", PAL["brick_bg"], "#E4B4B1", PAL["brick"], w=364, h=26, font_size=11, mono=False),

        # Right Panel: Neo4j Native Graph
        _card(494, 98, 434, 414, "Neo4j: Index-Free Adjacency (Direct Pointers)", "moss"),
        _text(512, 146, "Each node stores direct RAM pointers to its neighbors", 11.5, PAL["ink"], "700"),
        # Nodes: Aarav -> Diya -> MTH-115
        graph_edge(574, 236, 712, 236, ":FRIEND", PAL["moss"], 2.8, True, 30, label_offset=-18),
        graph_edge(712, 236, 850, 236, ":ENROLLED", PAL["clay"], 2.8, True, 30, label_offset=-18),
        _curved_edge(574, 236, 850, 236, bend=58, color=PAL["slate"], width=2.2, label=":ENROLLED", directed=True, r=30),
        _node(574, 236, "Aarav", 30, PAL["moss_bg"], PAL["moss"], PAL["moss"], 12),
        _node(712, 236, "Diya", 30, PAL["moss_bg"], PAL["moss"], PAL["moss"], 12),
        _node(850, 236, "MTH115", 30, PAL["clay_bg"], PAL["clay"], PAL["clay"], 11),
        _text(574, 196, ":Student", 10.5, PAL["moss"], "700", "middle", mono=True),
        _text(712, 196, ":Student", 10.5, PAL["moss"], "700", "middle", mono=True),
        _text(850, 196, ":Course", 10.5, PAL["clay"], "700", "middle", mono=True),

        # Pointer callouts
        _pill(643, 258, "O(1) ptr", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=66, h=18, font_size=9.5),
        _pill(781, 258, "O(1) ptr", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=66, h=18, font_size=9.5),

        rect_box(510, 352, 402, 88, "", "", PAL["moss_bg"], PAL["moss_bd"], PAL["ink"], rx=10),
        _text(526, 378, "MATCH (:Student {name:'Aarav'})-[:FRIEND]->", 10.5, PAL["moss"], "700", mono=True),
        _text(526, 398, "      (:Student)-[:ENROLLED]->(c:Course)", 10.5, PAL["moss"], "700", mono=True),
        _text(526, 422, "RETURN DISTINCT c.code;", 10.5, PAL["clay"], "700", mono=True),
        _pill(711, 476, "O(k) local traversal — independent of total DB size!", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=368, h=26, font_size=11, mono=False),
    ]
    svg = wrap_svg(
        "MTH-4.2",
        "RDBMS Multi-JOIN vs Neo4j Index-Free Adjacency",
        "Comparing relational B-Tree foreign-key joins against native O(1) graph pointer traversal",
        "\n  ".join(parts),
    )
    return _meta(
        "math-rdbms-vs-neo4j",
        "sub-math-u4",
        "MTH-4.2",
        "RDBMS Multi-JOIN vs Neo4j Index-Free Adjacency",
        "Side-by-side comparison of 3-table SQL JOIN traversal versus Neo4j's native Index-Free Adjacency direct memory pointer hops.",
        ["rdbms", "neo4j", "index-free-adjacency", "sql-joins", "performance"],
        svg,
    )


def _d24_neo4j_lpg_cypher() -> dict:
    parts = [
        # Top card: Visual Labeled Property Graph
        _card(32, 98, 896, 204, "Labeled Property Graph (LPG) Instance", "moss"),
        # Arrow between Student and Course
        graph_edge(254, 212, 696, 212, "", PAL["clay"], 3.2, True, 56),
        # Relationship property box sitting cleanly above edge
        rect_box(360, 146, 230, 52, "[:ENROLLED_IN]", "{ sem: 1, grade: \"A+\" }", PAL["clay_bg"], PAL["clay"], PAL["clay"], rx=10, title_size=13, mono=True),
        _text(475, 236, "Directed, Typed Relationship + Key-Value Properties", 11, PAL["clay"], "700", "middle"),

        # Left Node: Student
        f'<circle cx="198" cy="212" r="56" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2.8"/>',
        _text(198, 192, ":Student", 12.5, PAL["moss"], "700", "middle", mono=True),
        _text(198, 214, 'name: "Aarav"', 11, PAL["ink"], "700", "middle", mono=True),
        _text(198, 232, "roll: 104", 11, PAL["ink2"], "400", "middle", mono=True),
        _pill(198, 282, "Node Label + Properties", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=170, h=20, font_size=10),

        # Right Node: Course
        f'<circle cx="754" cy="212" r="56" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="2.8"/>',
        _text(754, 192, ":Course", 12.5, PAL["slate"], "700", "middle", mono=True),
        _text(754, 214, 'code: "MTH-115"', 10.5, PAL["ink"], "700", "middle", mono=True),
        _text(754, 232, "credits: 4", 11, PAL["ink2"], "400", "middle", mono=True),
        _pill(754, 282, "Node Label + Properties", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=170, h=20, font_size=10),

        # Bottom-left: Annotated Cypher Query Block
        _card(32, 318, 558, 194, "Cypher Query Language (CQL) — ASCII-Art Pattern Matching", "slate"),
        f'<rect x="48" y="362" width="526" height="134" rx="10" fill="#1C1917" stroke="{PAL["slate"]}" stroke-width="1.4"/>',
        _text(64, 388, 'MATCH (s:Student {name: "Aarav"})', 12, "#A7F3D0", "700", mono=True),
        _text(64, 412, '      -[r:ENROLLED_IN {sem: 1}]->(c:Course)', 12, "#FDBA74", "700", mono=True),
        _text(64, 436, 'WHERE c.code = "MTH-115"', 12, "#93C5FD", "700", mono=True),
        _text(64, 460, 'RETURN s.name AS Student, c.code AS Course, r.grade;', 12, "#FAF8F3", "700", mono=True),
        _text(64, 484, '// Output:  "Aarav"  |  "MTH-115"  |  "A+"', 11, "#A8A29E", "400", mono=True),

        # Bottom-right: Clause Breakdown Legend
        _card(608, 318, 320, 194, "Cypher Syntax Anatomy", "ochre"),
        _pill(666, 372, "(s:Label)", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], w=92, h=22, font_size=10.5),
        _text(722, 376, "Parentheses = Node", 11.5, PAL["ink2"], "700"),
        _pill(666, 404, "-[r:TYPE]->", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], w=92, h=22, font_size=10.5),
        _text(722, 408, "Brackets+Arrow = Edge", 11.5, PAL["ink2"], "700"),
        _pill(666, 436, "{k: v}", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], w=92, h=22, font_size=10.5),
        _text(722, 440, "Braces = Properties", 11.5, PAL["ink2"], "700"),
        _pill(666, 468, "MATCH", PAL["slate_bg"], PAL["slate_bd"], PAL["slate"], w=92, h=22, font_size=10.5),
        _text(722, 472, "Find subgraph pattern", 11.5, PAL["ink2"], "700"),
        _text(768, 500, "WHERE filters • RETURN projects", 11, PAL["muted"], "700", "middle", mono=True),
    ]
    svg = wrap_svg(
        "MTH-4.3",
        "Neo4j Labeled Property Graph & Cypher (CQL) Anatomy",
        "Mapping (:Student)-[:ENROLLED_IN]->(:Course) visual nodes and edges directly to Cypher clauses",
        "\n  ".join(parts),
    )
    return _meta(
        "math-neo4j-lpg-cypher",
        "sub-math-u4",
        "MTH-4.3",
        "Neo4j Labeled Property Graph & Cypher (CQL) Anatomy",
        "Visualizes a Neo4j Labeled Property Graph instance paired with an annotated MATCH/WHERE/RETURN Cypher query and syntax breakdown.",
        ["neo4j", "cypher", "lpg", "property-graph", "cql"],
        svg,
    )


# ===========================================================================
# PUBLIC ENTRYPOINT
# ===========================================================================

def get_math_diagrams() -> list[dict]:
    """Return all 24 Graph Theory & Neo4j SVG diagram records for MTH-115-T."""
    return [
        # Unit 1 (9)
        _d01_unit1_map(),
        _d02_graph_anatomy(),
        _d03_graph_taxonomy(),
        _d04_handshaking_proof(),
        _d05_havel_hakimi_trace(),
        _d06_special_graphs(),
        _d07_bipartite_2color(),
        _d08_subgraphs_complement(),
        _d09_adj_incidence_matrix(),
        # Unit 2 (7)
        _d10_unit2_map(),
        _d11_isomorphism_bijection(),
        _d12_walk_trail_path_cycle(),
        _d13_cut_vertex_bridge(),
        _d14_euler_hamilton_konigsberg(),
        _d15_trees_properties(),
        _d16_tree_traversals(),
        # Unit 3 (5)
        _d17_unit3_map(),
        _d18_kruskal_mst_trace(),
        _d19_prim_mst_trace(),
        _d20_dijkstra_trace(),
        _d21_bfs_vs_dfs(),
        # Unit 4 (3)
        _d22_unit4_map(),
        _d23_rdbms_vs_neo4j(),
        _d24_neo4j_lpg_cypher(),
    ]
