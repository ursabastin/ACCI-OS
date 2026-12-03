"""30 Warm-Editorial SVG diagrams for Digital Electronics (18) and Web Designing (12).
ACCI OS v1.3.0 — FY BCA (Science) Sem I.
"""
from .svg_kit import (
    PAL,
    FONT_SANS,
    FONT_MONO,
    esc,
    wrap_svg,
    rect_box,
    arrow,
    diamond,
    logic_gate,
    dip_ic,
    table_svg,
)


def _meta(id_, subject_id, unit_id, fig_code, title, caption, tags, svg):
    return {
        "id": id_,
        "subjectId": subject_id,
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


def _card(x, y, w, h, header="", fill=None, stroke=None, hdr_fill=None, hdr_color=None, rx=12):
    fill = fill or PAL["card"]
    stroke = stroke or PAL["border_strong"]
    hdr_fill = hdr_fill or PAL["rail"]
    hdr_color = hdr_color or PAL["ink"]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
    if header:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="{rx}" fill="{hdr_fill}"/>')
        out.append(f'<rect x="{x}" y="{y+18}" width="{w}" height="12" fill="{hdr_fill}"/>')
        out.append(f'<line x1="{x}" y1="{y+30}" x2="{x+w}" y2="{y+30}" stroke="{stroke}" stroke-width="1.1"/>')
        out.append(
            f'<text x="{x+14}" y="{y+20}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{hdr_color}">{esc(header)}</text>'
        )
    return "\n  ".join(out)


def _pill(x, y, w, h, text, fill=None, stroke=None, color=None, mono=True, size=11.5):
    fill = fill or PAL["moss_bg"]
    stroke = stroke or PAL["moss_bd"]
    color = color or PAL["moss"]
    font = FONT_MONO if mono else FONT_SANS
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        f'<text x="{x+w/2}" y="{y+h/2+4}" text-anchor="middle" font-family="{font}" font-size="{size}" font-weight="700" fill="{color}">{esc(text)}</text>'
    )


def _txt(x, y, text, size=12, color=None, bold=False, mono=False, anchor="start"):
    color = color or PAL["ink"]
    font = FONT_MONO if mono else FONT_SANS
    fw = ' font-weight="700"' if bold else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}"{fw} fill="{color}">{esc(text)}</text>'


def _wire(pts, color=None, width=2.0, dashed=False):
    color = color or PAL["ink2"]
    dash = ' stroke-dasharray="5,4"' if dashed else ""
    pstr = " ".join(f"{px},{py}" for px, py in pts)
    return f'<polyline points="{pstr}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{dash}/>'


def _dot(x, y, r=3.5, color=None):
    color = color or PAL["ink"]
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def _code_lines(x, y, lines, line_h=18, size=11.2, color=None):
    color = color or PAL["ink"]
    out = []
    for i, ln in enumerate(lines):
        if isinstance(ln, tuple):
            txt, col = ln
        else:
            txt, col = ln, color
        out.append(_txt(x, y + i * line_h, txt, size=size, color=col, mono=True))
    return "\n  ".join(out)


# ============================================================================
# DIGITAL ELECTRONICS (18 DIAGRAMS)
# ============================================================================

def _d01_number_systems():
    b = []
    # Left Conversion Wheel (x=36..560)
    b.append(_card(36, 98, 524, 420, "Radix Conversion Wheel (Base 2, 8, 10, 16)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Subtle ring
    b.append(f'<circle cx="298" cy="316" r="118" fill="none" stroke="{PAL["border"]}" stroke-width="1.6" stroke-dasharray="6,5"/>')

    # Four Radix Nodes
    b.append(rect_box(218, 146, 160, 56, "Decimal (Base 10)", "Digits: 0 – 9", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"]))
    b.append(rect_box(54, 286, 152, 58, "Binary (Base 2)", "Bits: 0, 1", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"]))
    b.append(rect_box(390, 286, 154, 58, "Hex (Base 16)", "0–9, A–F", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"]))
    b.append(rect_box(218, 434, 160, 56, "Octal (Base 8)", "Digits: 0 – 7", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"]))

    # Center bridge hub
    b.append(_pill(238, 300, 120, 30, "Binary Hub", fill=PAL["rail"], stroke=PAL["border_strong"], color=PAL["ink"], mono=False, size=12))

    # Arrows around the wheel + hub
    # Decimal <-> Binary
    b.append(arrow(218, 184, 130, 282, color=PAL["moss"], marker="arr-moss"))
    b.append(arrow(146, 286, 232, 202, color=PAL["ochre"], marker="arr"))
    b.append(_pill(62, 210, 114, 22, "÷2  /  ×2ⁿ", fill=PAL["card"], stroke=PAL["moss_bd"], color=PAL["moss"], size=10.5))

    # Decimal <-> Hex
    b.append(arrow(378, 184, 466, 282, color=PAL["slate"], marker="arr-slate"))
    b.append(arrow(450, 286, 364, 202, color=PAL["ochre"], marker="arr"))
    b.append(_pill(420, 210, 122, 22, "÷16 / ×16ⁿ", fill=PAL["card"], stroke=PAL["slate_bd"], color=PAL["slate"], size=10.5))

    # Binary <-> Octal (3-bit)
    b.append(arrow(130, 346, 216, 444, color=PAL["clay"], marker="arr-clay"))
    b.append(arrow(230, 434, 146, 344, color=PAL["moss"], marker="arr-moss"))
    b.append(_pill(56, 394, 126, 22, "3-Bit Group", fill=PAL["clay_bg"], stroke=PAL["clay_bd"], color=PAL["clay"], size=10.5))

    # Octal <-> Hex via Binary note / direct
    b.append(arrow(466, 346, 380, 444, color=PAL["slate"], marker="arr-slate", dashed=True))
    b.append(_pill(410, 394, 132, 22, "Via 3↔4 Bits", fill=PAL["card"], stroke=PAL["border_strong"], color=PAL["muted"], size=10.5))

    # Binary <-> Hex direct horizontal through hub
    b.append(arrow(206, 315, 236, 315, color=PAL["slate"], marker="arr-slate"))
    b.append(arrow(358, 315, 388, 315, color=PAL["slate"], marker="arr-slate"))
    b.append(_pill(232, 338, 132, 22, "4-Bit Group (Hex)", fill=PAL["slate_bg"], stroke=PAL["slate_bd"], color=PAL["slate"], size=10.5))

    # Right Worked Example Panel (x=576..924)
    b.append(_card(576, 98, 348, 420, "Worked Example: Convert 101101₂", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))

    # Bit cells for 101101
    bits = [("1", "32", True), ("0", "16", False), ("1", "8", True), ("1", "4", True), ("0", "2", False), ("1", "1", True)]
    b.append(_txt(594, 150, "Step 1 • Positional Weights (2⁵ down to 2⁰)", size=11.5, color=PAL["ink2"], bold=True))
    for i, (bit, wt, on) in enumerate(bits):
        bx = 594 + i * 52
        fl = PAL["moss_bg"] if on else PAL["rail"]
        st = PAL["moss"] if on else PAL["border_strong"]
        tc = PAL["moss"] if on else PAL["muted"]
        b.append(rect_box(bx, 160, 44, 34, bit, fill=fl, stroke=st, title_color=tc, rx=7, title_size=15, mono=True))
        b.append(_txt(bx + 22, 210, wt, size=10.5, color=PAL["muted"], mono=True, anchor="middle"))

    # Decimal conversion box
    b.append(rect_box(594, 224, 312, 58, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=9))
    b.append(_txt(606, 245, "Binary → Decimal (Sum active weights):", size=11, color=PAL["ochre"], bold=True))
    b.append(_txt(606, 267, "32 + 0 + 8 + 4 + 0 + 1  =  45₁₀", size=12.5, color=PAL["ink"], bold=True, mono=True))

    # Octal conversion box
    b.append(rect_box(594, 294, 312, 82, fill=PAL["clay_bg"], stroke=PAL["clay_bd"], rx=9))
    b.append(_txt(606, 315, "Binary → Octal (Group 3 bits right→left):", size=11, color=PAL["clay"], bold=True))
    b.append(_pill(608, 326, 74, 24, "1 0 1", fill=PAL["card"], stroke=PAL["clay"], color=PAL["clay"]))
    b.append(_pill(692, 326, 74, 24, "1 0 1", fill=PAL["card"], stroke=PAL["clay"], color=PAL["clay"]))
    b.append(arrow(774, 338, 808, 338, color=PAL["clay"], marker="arr-clay"))
    b.append(_pill(814, 324, 78, 28, "55₈", fill=PAL["clay"], stroke=PAL["clay"], color="#FFFFFF", size=13))
    b.append(_txt(645, 366, "5", size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(729, 366, "5", size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # Hex conversion box
    b.append(rect_box(594, 388, 312, 84, fill=PAL["slate_bg"], stroke=PAL["slate_bd"], rx=9))
    b.append(_txt(606, 409, "Binary → Hex (Pad left to 4-bit groups):", size=11, color=PAL["slate"], bold=True))
    b.append(_pill(608, 420, 82, 24, "0010", fill=PAL["card"], stroke=PAL["slate"], color=PAL["slate"]))
    b.append(_pill(700, 420, 82, 24, "1101", fill=PAL["card"], stroke=PAL["slate"], color=PAL["slate"]))
    b.append(arrow(788, 432, 814, 432, color=PAL["slate"], marker="arr-slate"))
    b.append(_pill(818, 418, 76, 28, "2D₁₆", fill=PAL["slate"], stroke=PAL["slate"], color="#FFFFFF", size=13))
    b.append(_txt(649, 460, "2", size=11, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(741, 460, "13 = D", size=11, color=PAL["slate"], bold=True, mono=True, anchor="middle"))

    # Final equivalence bar
    b.append(_pill(594, 482, 312, 26, "101101₂  =  55₈  =  45₁₀  =  2D₁₆", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))

    svg = wrap_svg("ELC-1.1", "Number System Conversion Wheel", "Inter-conversion between Binary, Octal (3-bit), Hex (4-bit), and Decimal with 101101₂ example", "\n  ".join(b))
    return _meta(
        "elec-number-systems", "sub-elec", "sub-elec-u1", "ELC-1.1",
        "Number System Conversion Wheel",
        "Radix conversion wheel linking Binary, Octal (3-bit grouping), Hexadecimal (4-bit grouping), and Decimal with a step-by-step conversion of 101101₂ = 55₈ = 45₁₀ = 2D₁₆.",
        ["number-systems", "binary", "octal", "hexadecimal", "decimal", "conversion"],
        svg,
    )


def _d02_twos_complement():
    b = []
    # Top Pipeline (y=98..210)
    b.append(_card(36, 98, 888, 110, "2's Complement Subtraction Pipeline:  A − B  =  A + B' + 1", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    steps = [
        (54, "1. Subtrahend B", "4-bit input B", PAL["rail"], PAL["border_strong"], PAL["ink"]),
        (274, "2. 1's Comp (B')", "Flip 0 ↔ 1 bits", PAL["ochre_bg"], PAL["ochre"], PAL["ochre"]),
        (494, "3. 2's Comp (B'+1)", "Add +1 to LSB", PAL["clay_bg"], PAL["clay"], PAL["clay"]),
        (714, "4. Add A + (B'+1)", "Check End Carry", PAL["moss_bg"], PAL["moss"], PAL["moss"]),
    ]
    for sx, t, sub, fl, st, tc in steps:
        b.append(rect_box(sx, 140, 188, 54, t, sub, fill=fl, stroke=st, title_color=tc, rx=10, title_size=12.5))
    b.append(arrow(242, 167, 272, 167, color=PAL["ink2"]))
    b.append(arrow(462, 167, 492, 167, color=PAL["ink2"]))
    b.append(arrow(682, 167, 712, 167, color=PAL["ink2"]))

    # Case 1: Positive Result (Carry Out = 1 -> Discard)
    b.append(_card(36, 224, 434, 294, "Case 1: End Carry = 1 → Positive Result (Discard Carry)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(_txt(54, 274, "Compute:  7 − 5   (A = 0111₂ ,  B = 0101₂)", size=12, color=PAL["ink"], bold=True, mono=True))
    b.append(_txt(54, 300, "Step 1 (1's Comp of B):   0101  →  1010", size=11.5, color=PAL["ink2"], mono=True))
    b.append(_txt(54, 322, "Step 2 (2's Comp B'+1):   1010 + 1  =  1011", size=11.5, color=PAL["moss"], bold=True, mono=True))

    # Binary Addition Table
    b.append(rect_box(54, 338, 398, 108, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_txt(86, 362, "    A  =   0  1  1  1   (+7)", size=12.5, color=PAL["ink"], mono=True))
    b.append(_txt(86, 384, "+ 2'sB =   1  0  1  1   (−5)", size=12.5, color=PAL["ink"], mono=True))
    b.append(f'<line x1="78" y1="395" x2="352" y2="395" stroke="{PAL["ink2"]}" stroke-width="1.4"/>')
    b.append(rect_box(134, 404, 28, 28, "1", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=6, title_size=13, mono=True))
    b.append(_txt(172, 424, "0  0  1  0   (= +2₁₀)", size=13, color=PAL["moss"], bold=True, mono=True))
    b.append(_pill(54, 460, 166, 36, "Carry = 1 → DISCARD", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))
    b.append(_pill(232, 460, 220, 36, "Final Answer: +0010₂ (+2)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))

    # Case 2: Negative Result (Carry Out = 0 -> Re-complement)
    b.append(_card(490, 224, 434, 294, "Case 2: End Carry = 0 → Negative Result (2's Comp)", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    b.append(_txt(508, 274, "Compute:  5 − 7   (A = 0101₂ ,  B = 0111₂)", size=12, color=PAL["ink"], bold=True, mono=True))
    b.append(_txt(508, 300, "Step 1 (1's Comp of B):   0111  →  1000", size=11.5, color=PAL["ink2"], mono=True))
    b.append(_txt(508, 322, "Step 2 (2's Comp B'+1):   1000 + 1  =  1001", size=11.5, color=PAL["clay"], bold=True, mono=True))

    b.append(rect_box(508, 338, 398, 108, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_txt(540, 362, "    A  =   0  1  0  1   (+5)", size=12.5, color=PAL["ink"], mono=True))
    b.append(_txt(540, 384, "+ 2'sB =   1  0  0  1   (−7)", size=12.5, color=PAL["ink"], mono=True))
    b.append(f'<line x1="532" y1="395" x2="806" y2="395" stroke="{PAL["ink2"]}" stroke-width="1.4"/>')
    b.append(rect_box(588, 404, 28, 28, "0", fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["muted"], rx=6, title_size=13, mono=True))
    b.append(_txt(626, 424, "1  1  1  0   (Neg!)", size=13, color=PAL["clay"], bold=True, mono=True))
    b.append(_pill(508, 460, 198, 36, "2's Comp(1110) = 0010", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], size=11))
    b.append(_pill(716, 460, 190, 36, "Final Answer: −2₁₀", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))

    svg = wrap_svg("ELC-1.2", "1's & 2's Complement Subtraction", "Visual binary subtraction pipeline showing carry discard (positive) vs re-complement (negative)", "\n  ".join(b))
    return _meta(
        "elec-twos-complement", "sub-elec", "sub-elec-u1", "ELC-1.2",
        "1's & 2's Complement Subtraction Pipeline",
        "Step-by-step binary subtraction using 2's complement arithmetic (A − B = A + B' + 1), contrasting end-carry discard for positive differences against re-complementation for negative results.",
        ["twos-complement", "ones-complement", "binary-subtraction", "signed-arithmetic"],
        svg,
    )


def _d03_binary_gray_converter():
    b = []
    # Left Card: Binary -> Gray
    b.append(_card(36, 98, 434, 314, "4-Bit Binary → Gray Code Converter (Lab #2)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    ys = [156, 218, 282, 346]
    # Direct MSB wire B3 -> G3
    b.append(_txt(64, 160, "B3", size=12.5, color=PAL["moss"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(74, 156), (392, 156)], color=PAL["moss"], width=2.2))
    b.append(_txt(402, 160, "G3 = B3", size=11.5, color=PAL["moss"], bold=True, mono=True))

    # B2, B1, B0 inputs and 3 XOR gates (scale=0.85 -> inputs at dy=11.9, 28.9; output at dx=64.6, dy=20.4)
    gx = 200
    g_ys = [196, 260, 324]
    in_labels = ["B2", "B1", "B0"]
    out_labels = ["G2 = B3⊕B2", "G1 = B2⊕B1", "G0 = B1⊕B0"]
    # Tap vertical lines from B3, B2, B1
    b.append(_dot(126, 156, 3.5, PAL["moss"]))
    b.append(_wire([(126, 156), (126, 208), (gx, 208)], color=PAL["ink2"]))
    for i, gy in enumerate(g_ys):
        by = gy + 29
        b.append(_txt(64, by + 4, in_labels[i], size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
        b.append(_wire([(74, by), (gx, by)], color=PAL["ink2"]))
        if i < 2:
            tap_x = 126 + (i + 1) * 18
            b.append(_dot(tap_x, by, 3.5, PAL["ink2"]))
            b.append(_wire([(tap_x, by), (tap_x, g_ys[i + 1] + 12), (gx, g_ys[i + 1] + 12)], color=PAL["ink2"]))
        b.append(logic_gate("XOR", gx, gy, scale=0.85))
        b.append(_wire([(gx + 65, gy + 20), (350, gy + 20)], color=PAL["moss"], width=2.1))
        b.append(_txt(358, gy + 24, out_labels[i], size=11, color=PAL["moss"], bold=True, mono=True))

    # Right Card: Gray -> Binary
    b.append(_card(490, 98, 434, 314, "4-Bit Gray → Binary Code Converter", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    b.append(_txt(518, 160, "G3", size=12.5, color=PAL["slate"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(528, 156), (812, 156)], color=PAL["slate"], width=2.2))
    b.append(_txt(822, 160, "B3 = G3", size=11.5, color=PAL["slate"], bold=True, mono=True))

    rx = 650
    g_in = ["G2", "G1", "G0"]
    b_out = ["B2 = B3⊕G2", "B1 = B2⊕G1", "B0 = B1⊕G0"]
    # Cascade feedback from B3 -> XOR1, B2 -> XOR2, B1 -> XOR3
    b.append(_dot(596, 156, 3.5, PAL["slate"]))
    b.append(_wire([(596, 156), (596, 208), (rx, 208)], color=PAL["slate"]))
    for i, gy in enumerate(g_ys):
        by = gy + 29
        b.append(_txt(518, by + 4, g_in[i], size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
        b.append(_wire([(528, by), (rx, by)], color=PAL["ink2"]))
        b.append(logic_gate("XOR", rx, gy, scale=0.85))
        b.append(_wire([(rx + 65, gy + 20), (806, gy + 20)], color=PAL["slate"], width=2.1))
        b.append(_txt(814, gy + 24, b_out[i], size=11, color=PAL["slate"], bold=True, mono=True))
        if i < 2:
            fb_x = rx + 82 + i * 14
            b.append(_dot(fb_x, gy + 20, 3.5, PAL["clay"]))
            mid_y = gy + 48
            b.append(_wire([(fb_x, gy + 20), (fb_x, mid_y), (618, mid_y), (618, g_ys[i + 1] + 12), (rx, g_ys[i + 1] + 12)], color=PAL["clay"], width=1.8))

    # Bottom Worked Example & Lab #2 Bar
    b.append(_card(36, 426, 888, 92, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=12))
    b.append(_txt(54, 452, "Worked Bit-by-Bit XOR Rule (IC 7486 Quad 2-Input XOR — Lab #2):", size=12, color=PAL["ochre"], bold=True))
    b.append(_pill(54, 466, 214, 34, "Binary:  1  0  1  1", fill=PAL["card"], stroke=PAL["moss"], color=PAL["moss"], size=12))
    b.append(arrow(274, 483, 336, 483, color=PAL["ochre"], label="XOR", label_dy=-7))
    b.append(_pill(344, 466, 206, 34, "Gray:    1  1  1  0", fill=PAL["card"], stroke=PAL["slate"], color=PAL["slate"], size=12))
    b.append(_txt(570, 476, "G3=1,  G2=1⊕0=1,  G1=0⊕1=1,  G0=1⊕1=0", size=11.5, color=PAL["ink"], mono=True, bold=True))
    b.append(_txt(570, 498, "Unit-Distance Property: Adjacent numbers differ by only 1 bit.", size=11, color=PAL["muted"]))

    svg = wrap_svg("ELC-1.3", "Binary ↔ Gray Code Converter", "4-bit Binary-to-Gray and Gray-to-Binary circuits using 3 XOR gates (IC 7486, Lab #2)", "\n  ".join(b))
    return _meta(
        "elec-binary-gray-converter", "sub-elec", "sub-elec-u1", "ELC-1.3",
        "Binary ↔ Gray Code Converter (Lab #2)",
        "4-bit Binary-to-Gray and Gray-to-Binary XOR gate converter circuits using IC 7486, demonstrating bit-by-bit XOR rules and Gray code's unit-distance property.",
        ["gray-code", "binary-to-gray", "xor", "ic-7486", "lab-2"],
        svg,
    )


def _d04_logic_gates_atlas():
    b = []
    gates = [
        ("AND", "Y = A · B", "IC 7408", "00→0  01→0\n10→0  11→1", PAL["moss"], PAL["moss_bg"]),
        ("OR", "Y = A + B", "IC 7432", "00→0  01→1\n10→1  11→1", PAL["slate"], PAL["slate_bg"]),
        ("NOT", "Y = A'", "IC 7404", "0 → 1\n1 → 0", PAL["clay"], PAL["clay_bg"]),
        ("NAND", "Y = (A · B)'", "IC 7400", "00→1  01→1\n10→1  11→0", PAL["ochre"], PAL["ochre_bg"]),
        ("NOR", "Y = (A + B)'", "IC 7402", "00→1  01→0\n10→0  11→0", PAL["brick"], PAL["brick_bg"]),
        ("XOR", "Y = A ⊕ B", "IC 7486", "00→0  01→1\n10→1  11→0", PAL["moss"], PAL["moss_bg"]),
        ("XNOR", "Y = (A ⊕ B)'", "IC 74266", "00→1  01→0\n10→0  11→1", PAL["slate"], PAL["slate_bg"]),
    ]
    cw, ch, gap = 212, 198, 14
    for idx, (kind, eq, ic, tt, col, bg) in enumerate(gates):
        row, c = divmod(idx, 4)
        x = 36 + c * (cw + gap)
        y = 102 + row * (ch + 18)
        b.append(_card(x, y, cw, ch, fill=PAL["card"], stroke=PAL["border_strong"], rx=12))
        b.append(_pill(x + 12, y + 12, 74, 24, kind, fill=bg, stroke=col, color=col, size=11.5))
        b.append(_pill(x + 124, y + 12, 76, 24, ic, fill=PAL["rail"], stroke=PAL["border"], color=PAL["ink2"], size=10.5))
        # Gate symbol centered
        gx = x + (cw - 78) / 2
        gy = y + 50
        b.append(logic_gate(kind, gx, gy, scale=0.95))
        # Pin labels A, B, Y
        if kind == "NOT":
            b.append(_txt(gx - 6, gy + 27, "A", size=11, color=PAL["ink2"], bold=True, mono=True, anchor="end"))
        else:
            b.append(_txt(gx - 6, gy + 17, "A", size=11, color=PAL["ink2"], bold=True, mono=True, anchor="end"))
            b.append(_txt(gx - 6, gy + 36, "B", size=11, color=PAL["ink2"], bold=True, mono=True, anchor="end"))
        b.append(_txt(gx + 80, gy + 27, "Y", size=11, color=col, bold=True, mono=True))
        # Equation
        b.append(_txt(x + cw / 2, y + 122, eq, size=13, color=col, bold=True, mono=True, anchor="middle"))
        # Truth box
        b.append(rect_box(x + 14, y + 136, cw - 28, 48, fill=PAL["bg"], stroke=PAL["border"], rx=8))
        tt_lines = tt.split("\n")
        b.append(_txt(x + cw / 2, y + 156, tt_lines[0], size=11, color=PAL["ink2"], mono=True, anchor="middle"))
        b.append(_txt(x + cw / 2, y + 175, tt_lines[1], size=11, color=PAL["ink2"], mono=True, anchor="middle"))

    # 8th Slot: Classification Key Card
    kx, ky = 36 + 3 * (cw + gap), 102 + ch + 18
    b.append(_card(kx, ky, cw, ch, "Gate Classification", hdr_fill=PAL["rail"], hdr_color=PAL["ink"]))
    b.append(_pill(kx + 14, ky + 44, 184, 28, "Basic: AND, OR, NOT", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], mono=False, size=11))
    b.append(_pill(kx + 14, ky + 82, 184, 28, "Universal: NAND, NOR", fill=PAL["clay_bg"], stroke=PAL["clay_bd"], color=PAL["clay"], mono=False, size=11))
    b.append(_pill(kx + 14, ky + 120, 184, 28, "Derived: XOR, XNOR", fill=PAL["slate_bg"], stroke=PAL["slate_bd"], color=PAL["slate"], mono=False, size=11))
    b.append(_txt(kx + cw / 2, ky + 174, "Bubble ○ = Active Inversion", size=10.8, color=PAL["muted"], anchor="middle"))

    svg = wrap_svg("ELC-2.1", "IEEE Logic Gates Atlas", "Authentic IEEE symbols, Boolean equations, 74xx IC codes, and truth outputs for all 7 logic gates", "\n  ".join(b))
    return _meta(
        "elec-logic-gates-atlas", "sub-elec", "sub-elec-u2", "ELC-2.1",
        "Logic Gates Atlas (IEEE Symbols)",
        "Complete reference atlas of all 7 fundamental, universal, and derived logic gates (AND, OR, NOT, NAND, NOR, XOR, XNOR) with IEEE symbols, Boolean formulas, 74xx IC IDs, and truth outputs.",
        ["logic-gates", "ieee-symbols", "boolean-algebra", "truth-table", "74xx"],
        svg,
    )


def _d05_universal_gates():
    b = []
    # Left Side: 3 NAND-only realization cards (x=36..604)
    # 1) NOT using 1 NAND
    b.append(_card(36, 98, 568, 122, "1. NOT Gate using 1 NAND (Tie both inputs together)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(_txt(78, 175, "A", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(88, 171), (150, 171)], color=PAL["ink2"]))
    b.append(_dot(150, 171, 3.5, PAL["ink2"]))
    b.append(_wire([(150, 161), (190, 161)], color=PAL["ink2"]))
    b.append(_wire([(150, 181), (190, 181)], color=PAL["ink2"]))
    b.append(_wire([(150, 161), (150, 181)], color=PAL["ink2"]))
    b.append(logic_gate("NAND", 190, 147, scale=1.0))
    b.append(_wire([(268, 171), (362, 171)], color=PAL["moss"], width=2.2))
    b.append(_pill(372, 156, 212, 30, "Y = (A · A)' = A'", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=12))

    # 2) AND using 2 NANDs
    b.append(_card(36, 234, 568, 130, "2. AND Gate using 2 NANDs (NAND followed by NAND-NOT)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    b.append(_txt(78, 298, "A", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(78, 318, "B", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(88, 294), (138, 294)], color=PAL["ink2"]))
    b.append(_wire([(88, 314), (138, 314)], color=PAL["ink2"]))
    b.append(logic_gate("NAND", 138, 280, scale=1.0))
    b.append(_wire([(216, 304), (274, 304)], color=PAL["ink2"]))
    b.append(_txt(245, 292, "(AB)'", size=10.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_dot(274, 304, 3.5, PAL["ink2"]))
    b.append(_wire([(274, 294), (274, 314)], color=PAL["ink2"]))
    b.append(_wire([(274, 294), (304, 294)], color=PAL["ink2"]))
    b.append(_wire([(274, 314), (304, 314)], color=PAL["ink2"]))
    b.append(logic_gate("NAND", 304, 280, scale=1.0))
    b.append(_wire([(382, 304), (424, 304)], color=PAL["slate"], width=2.2))
    b.append(_pill(430, 289, 156, 30, "Y = ((AB)')' = AB", fill=PAL["slate_bg"], stroke=PAL["slate"], color=PAL["slate"], size=11.5))

    # 3) OR using 3 NANDs
    b.append(_card(36, 378, 568, 140, "3. OR Gate using 3 NANDs (Invert inputs → NAND = De Morgan OR)", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    # Top NAND-NOT for A
    b.append(_txt(74, 440, "A", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(82, 436), (112, 436)], color=PAL["ink2"]))
    b.append(_dot(112, 436, 3, PAL["ink2"]))
    b.append(_wire([(112, 428), (112, 444)], color=PAL["ink2"]))
    b.append(_wire([(112, 428), (132, 428)], color=PAL["ink2"]))
    b.append(_wire([(112, 444), (132, 444)], color=PAL["ink2"]))
    b.append(logic_gate("NAND", 132, 417, scale=0.8))
    # Bottom NAND-NOT for B
    b.append(_txt(74, 488, "B", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(82, 484), (112, 484)], color=PAL["ink2"]))
    b.append(_dot(112, 484, 3, PAL["ink2"]))
    b.append(_wire([(112, 476), (112, 492)], color=PAL["ink2"]))
    b.append(_wire([(112, 476), (132, 476)], color=PAL["ink2"]))
    b.append(_wire([(112, 492), (132, 492)], color=PAL["ink2"]))
    b.append(logic_gate("NAND", 132, 465, scale=0.8))
    # Connect to 3rd NAND
    b.append(_wire([(194, 436), (242, 436), (242, 452), (274, 452)], color=PAL["ink2"]))
    b.append(_wire([(194, 484), (242, 484), (242, 468), (274, 468)], color=PAL["ink2"]))
    b.append(_txt(218, 428, "A'", size=10.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(218, 500, "B'", size=10.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(logic_gate("NAND", 274, 441, scale=0.8))
    b.append(_wire([(336, 460), (376, 460)], color=PAL["clay"], width=2.2))
    b.append(_pill(382, 445, 206, 30, "Y = (A' · B')' = A + B", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))

    # Right Side: Universal Gate Count Table & Notes (x=620..924)
    b.append(_card(620, 98, 304, 420, "Minimum Universal Gate Count", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))
    b.append(table_svg(
        636, 144, [112, 80, 80],
        ["Target Gate", "NANDs", "NORs"],
        [
            ["NOT", "1", "1"],
            ["AND", "2", "3"],
            ["OR", "3", "2"],
            ["NAND", "1", "4"],
            ["NOR", "4", "1"],
            ["XOR", "4", "5"],
            ["XNOR", "5", "4"],
        ],
        row_h=30,
        header_fill=PAL["ochre_bg"],
    ))
    b.append(rect_box(636, 400, 272, 102, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(650, 422, "Why Universal Gates Matter:", size=11.5, color=PAL["moss"], bold=True))
    b.append(_txt(650, 443, "• Any Boolean circuit can be built", size=11, color=PAL["ink2"]))
    b.append(_txt(650, 460, "  using ONLY IC 7400 (NAND) or", size=11, color=PAL["ink2"]))
    b.append(_txt(650, 477, "  IC 7402 (NOR) chips.", size=11, color=PAL["ink2"]))
    b.append(_txt(650, 495, "• Cuts IC inventory & chip area.", size=11, color=PAL["muted"]))

    svg = wrap_svg("ELC-2.2", "Universal Gates: NAND & NOR Realization", "Synthesizing NOT, AND, and OR from NAND-only logic with complete NAND vs NOR gate-count table", "\n  ".join(b))
    return _meta(
        "elec-universal-gates", "sub-elec", "sub-elec-u2", "ELC-2.2",
        "Universal Gates (NAND & NOR Realization)",
        "Implementation of basic logic gates (NOT, AND, OR) using exclusively NAND gates, alongside the minimum NAND-only and NOR-only gate count reference table.",
        ["universal-gates", "nand", "nor", "functional-completeness", "ic-7400"],
        svg,
    )


def _d06_demorgan_bubbles():
    b = []
    # Theorem 1 Panel (y=98..300)
    b.append(_card(36, 98, 888, 200, "De Morgan's First Theorem:  (A · B)'  =  A' + B'   (NAND ≡ Bubbled-OR)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Left: NAND gate
    b.append(_txt(86, 178, "A", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(86, 202, "B", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(96, 174), (132, 174)], color=PAL["ink2"]))
    b.append(_wire([(96, 198), (132, 198)], color=PAL["ink2"]))
    b.append(logic_gate("NAND", 132, 158, scale=1.15))
    b.append(_txt(232, 190, "(A·B)'", size=12.5, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(174, 244, "Standard NAND", size=11.5, color=PAL["muted"], anchor="middle"))

    # Center Bubble-Push Transformation Box
    b.append(rect_box(296, 152, 180, 74, "≡  Bubble Push", "AND → OR, Bubble ←", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=10, title_size=13))

    # Right: Bubbled-input OR gate
    bx, by = 528, 158
    b.append(_txt(bx - 22, by + 20, "A", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(bx - 22, by + 44, "B", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(logic_gate("OR", bx + 12, by, scale=1.15))
    # Input bubbles
    b.append(f'<circle cx="{bx+14}" cy="{by+16}" r="5.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
    b.append(f'<circle cx="{bx+14}" cy="{by+39}" r="5.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
    b.append(_wire([(bx - 12, by + 16), (bx + 8, by + 16)], color=PAL["ink2"]))
    b.append(_wire([(bx - 12, by + 39), (bx + 8, by + 39)], color=PAL["ink2"]))
    b.append(_txt(bx + 106, by + 31, "A' + B'", size=12.5, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(bx + 54, 244, "Bubbled-Input OR", size=11.5, color=PAL["muted"], anchor="middle"))

    # Proof Truth Table 1
    b.append(table_svg(
        704, 140, [36, 36, 64, 64],
        ["A", "B", "(AB)'", "A'+B'"],
        [["0", "0", "1", "1"], ["0", "1", "1", "1"], ["1", "0", "1", "1"], ["1", "1", "0", "0"]],
        row_h=28,
        header_fill=PAL["moss_bg"],
    ))

    # Theorem 2 Panel (y=314..516)
    b.append(_card(36, 314, 888, 202, "De Morgan's Second Theorem:  (A + B)'  =  A' · B'   (NOR ≡ Bubbled-AND)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    # Left: NOR gate
    b.append(_txt(86, 396, "A", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(86, 420, "B", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(96, 392), (132, 392)], color=PAL["ink2"]))
    b.append(_wire([(96, 416), (132, 416)], color=PAL["ink2"]))
    b.append(logic_gate("NOR", 132, 376, scale=1.15))
    b.append(_txt(234, 408, "(A+B)'", size=12.5, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(174, 462, "Standard NOR", size=11.5, color=PAL["muted"], anchor="middle"))

    # Center Bubble-Push Box
    b.append(rect_box(296, 370, 180, 74, "≡  Bubble Push", "OR → AND, Bubble ←", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=10, title_size=13))

    # Right: Bubbled-input AND gate
    bx2, by2 = 528, 376
    b.append(_txt(bx2 - 22, by2 + 20, "A", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(bx2 - 22, by2 + 44, "B", size=13, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(logic_gate("AND", bx2 + 12, by2, scale=1.15))
    b.append(f'<circle cx="{bx2+17}" cy="{by2+16}" r="5.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
    b.append(f'<circle cx="{bx2+17}" cy="{by2+39}" r="5.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
    b.append(_wire([(bx2 - 12, by2 + 16), (bx2 + 11, by2 + 16)], color=PAL["ink2"]))
    b.append(_wire([(bx2 - 12, by2 + 39), (bx2 + 11, by2 + 39)], color=PAL["ink2"]))
    b.append(_txt(bx2 + 104, by2 + 31, "A' · B'", size=12.5, color=PAL["slate"], bold=True, mono=True))
    b.append(_txt(bx2 + 54, 462, "Bubbled-Input AND", size=11.5, color=PAL["muted"], anchor="middle"))

    # Proof Truth Table 2
    b.append(table_svg(
        704, 356, [36, 36, 64, 64],
        ["A", "B", "(A+B)'", "A'·B'"],
        [["0", "0", "1", "1"], ["0", "1", "0", "0"], ["1", "0", "0", "0"], ["1", "1", "0", "0"]],
        row_h=28,
        header_fill=PAL["slate_bg"],
    ))

    svg = wrap_svg("ELC-2.3", "De Morgan's Laws & Bubble Pushing", "Visual gate equivalences: Break the bar, change the sign — (A·B)' = A'+B' and (A+B)' = A'·B'", "\n  ".join(b))
    return _meta(
        "elec-demorgan-bubbles", "sub-elec", "sub-elec-u2", "ELC-2.3",
        "De Morgan's Laws (Visual Bubble-Pushing)",
        "Graphical proof of De Morgan's dual theorems using bubble-pushing equivalences (NAND ≡ Bubbled-OR and NOR ≡ Bubbled-AND) verified by side-by-side truth tables.",
        ["demorgans-law", "bubble-pushing", "boolean-algebra", "nand", "nor"],
        svg,
    )


def _d07_kmap_2_3_var():
    b = []
    # Left Card: 2-Variable K-Map
    b.append(_card(36, 98, 328, 320, "2-Variable K-Map: F = Σm(1, 2, 3)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    kx, ky, cw, ch = 120, 180, 92, 74
    b.append(f'<line x1="{kx-44}" y1="{ky-34}" x2="{kx}" y2="{ky}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>')
    b.append(_txt(kx - 36, ky - 6, "A", size=12, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(kx - 14, ky - 22, "B", size=12, color=PAL["slate"], bold=True, mono=True))
    for c, lbl in enumerate(["0 (B')", "1 (B)"]):
        b.append(_txt(kx + c * cw + cw / 2, ky - 10, lbl, size=11, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    for r, lbl in enumerate(["0 (A')", "1 (A)"]):
        b.append(_txt(kx - 10, ky + r * ch + ch / 2 + 4, lbl, size=11, color=PAL["moss"], bold=True, mono=True, anchor="end"))
    vals2 = [["0", "1"], ["1", "1"]]
    m2 = [["m0", "m1"], ["m2", "m3"]]
    for r in range(2):
        for c in range(2):
            cx, cy = kx + c * cw, ky + r * ch
            b.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>')
            b.append(_txt(cx + 8, cy + 16, m2[r][c], size=9.5, color=PAL["muted"], mono=True))
            v = vals2[r][c]
            b.append(_txt(cx + cw / 2, cy + ch / 2 + 7, v, size=20, color=PAL["ink"] if v == "1" else PAL["muted"], bold=(v == "1"), mono=True, anchor="middle"))
    b.append(f'<rect x="{kx+cw+8}" y="{ky+8}" width="{cw-16}" height="{ch*2-16}" rx="14" fill="{PAL["slate_bg"]}" fill-opacity="0.45" stroke="{PAL["slate"]}" stroke-width="2.2"/>')
    b.append(f'<rect x="{kx+8}" y="{ky+ch+8}" width="{cw*2-16}" height="{ch-16}" rx="14" fill="{PAL["moss_bg"]}" fill-opacity="0.45" stroke="{PAL["moss"]}" stroke-width="2.2"/>')
    b.append(_pill(52, 348, 296, 26, "Pair(m1,m3)→B   •   Pair(m2,m3)→A", fill=PAL["bg"], stroke=PAL["border"], color=PAL["ink2"], size=10.5))
    b.append(_pill(84, 382, 232, 26, "Minimized SOP:  F = A + B", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))

    # Right Card: 3-Variable Gray-Coded K-Map F = Σm(1, 2, 3, 6, 7)
    b.append(_card(380, 98, 544, 320, "3-Variable Gray-Coded K-Map: F = Σm(1, 2, 3, 6, 7)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    x3, y3, w3, h3 = 468, 180, 102, 74
    b.append(f'<line x1="{x3-46}" y1="{y3-34}" x2="{x3}" y2="{y3}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>')
    b.append(_txt(x3 - 38, y3 - 6, "A", size=12, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(x3 - 18, y3 - 22, "BC", size=12, color=PAL["slate"], bold=True, mono=True))
    for c, lbl in enumerate(["00", "01", "11", "10"]):
        col_c = PAL["clay"] if c >= 2 else PAL["slate"]
        b.append(_txt(x3 + c * w3 + w3 / 2, y3 - 10, lbl, size=12, color=col_c, bold=True, mono=True, anchor="middle"))
    b.append(_txt(x3 + 2.5 * w3, y3 - 28, "Gray Order (11 before 10!)", size=10.2, color=PAL["clay"], bold=True, anchor="middle"))
    for r, lbl in enumerate(["0 (A')", "1 (A)"]):
        b.append(_txt(x3 - 10, y3 + r * h3 + h3 / 2 + 4, lbl, size=11, color=PAL["moss"], bold=True, mono=True, anchor="end"))

    vals3 = [["0", "1", "1", "1"], ["0", "0", "1", "1"]]
    m3 = [["m0", "m1", "m3", "m2"], ["m4", "m5", "m7", "m6"]]
    for r in range(2):
        for c in range(4):
            cx, cy = x3 + c * w3, y3 + r * h3
            b.append(f'<rect x="{cx}" y="{cy}" width="{w3}" height="{h3}" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>')
            b.append(_txt(cx + 8, cy + 16, m3[r][c], size=9.5, color=PAL["muted"], mono=True))
            v = vals3[r][c]
            b.append(_txt(cx + w3 / 2, cy + h3 / 2 + 7, v, size=20, color=PAL["ink"] if v == "1" else PAL["muted"], bold=(v == "1"), mono=True, anchor="middle"))

    # Quad (m3, m2, m7, m6) -> B (moss)
    b.append(f'<rect x="{x3+2*w3+8}" y="{y3+8}" width="{2*w3-16}" height="{2*h3-16}" rx="14" fill="{PAL["moss_bg"]}" fill-opacity="0.42" stroke="{PAL["moss"]}" stroke-width="2.4"/>')
    # Pair (m1, m3) -> A'C (clay)
    b.append(f'<rect x="{x3+w3+8}" y="{y3+14}" width="{2*w3-16}" height="{h3-28}" rx="12" fill="{PAL["clay_bg"]}" fill-opacity="0.45" stroke="{PAL["clay"]}" stroke-width="2.2"/>')

    b.append(_pill(402, 348, 224, 26, "Quad (m2,3,6,7)  →  B", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))
    b.append(_pill(640, 348, 262, 26, "Pair (m1,m3)  →  A'·C", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))
    b.append(_pill(474, 382, 360, 26, "Minimized SOP:   F(A,B,C) = B + A'C", fill=PAL["slate_bg"], stroke=PAL["slate"], color=PAL["slate"], size=12))

    # Bottom Power-of-2 Grouping Rule Strip (y=432..516)
    b.append(_card(36, 432, 888, 86, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=12))
    b.append(_txt(54, 456, "K-Map Grouping Rules (Always form largest power-of-2 groups: 2ⁿ adjacent cells):", size=12, color=PAL["ochre"], bold=True))
    b.append(_pill(54, 470, 254, 34, "Pair (2¹) → Drops 1 Variable", fill=PAL["card"], stroke=PAL["clay"], color=PAL["clay"], size=11.2))
    b.append(_pill(326, 470, 276, 34, "Quad (2²) → Drops 2 Variables", fill=PAL["card"], stroke=PAL["moss"], color=PAL["moss"], size=11.2))
    b.append(_pill(620, 470, 286, 34, "Octet (2³) → Drops 3 Variables", fill=PAL["card"], stroke=PAL["slate"], color=PAL["slate"], size=11.2))

    svg = wrap_svg("ELC-2.4", "2-Variable & 3-Variable K-Maps", "Gray-coded Karnaugh Map layouts showing Pair, Quad, and Octet elimination rules & SOP extraction", "\n  ".join(b))
    return _meta(
        "elec-kmap-2-3-var", "sub-elec", "sub-elec-u2", "ELC-2.4",
        "2-Variable & 3-Variable K-Map Simplification",
        "Gray-coded 2-variable and 3-variable Karnaugh Maps illustrating valid power-of-2 Pair/Quad groupings, variable elimination rules, and minimal SOP extraction.",
        ["k-map", "karnaugh-map", "gray-code", "sop", "boolean-minimization"],
        svg,
    )


def _d08_kmap_4_var_wrap():
    b = []
    # Left Card: 4-Variable K-Map (x=36..544)
    b.append(_card(36, 98, 508, 420, "4-Variable Toroidal K-Map  F(A,B,C,D) + Don't Cares (X)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    gx, gy, cw, ch = 128, 178, 92, 74
    b.append(f'<line x1="{gx-48}" y1="{gy-34}" x2="{gx}" y2="{gy}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>')
    b.append(_txt(gx - 42, gy - 6, "AB", size=12, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(gx - 22, gy - 22, "CD", size=12, color=PAL["slate"], bold=True, mono=True))

    col_hdrs = ["00", "01", "11", "10"]
    row_hdrs = ["00", "01", "11", "10"]
    for c, h in enumerate(col_hdrs):
        b.append(_txt(gx + c * cw + cw / 2, gy - 12, h, size=12, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    for r, h in enumerate(row_hdrs):
        b.append(_txt(gx - 12, gy + r * ch + ch / 2 + 4, h, size=12, color=PAL["moss"], bold=True, mono=True, anchor="end"))

    grid = [
        [("1", "0"), ("0", "1"), ("1", "3"), ("1", "2")],
        [("X", "4"), ("1", "5"), ("1", "7"), ("0", "6")],
        [("0", "12"), ("X", "13"), ("1", "15"), ("0", "14")],
        [("1", "8"), ("0", "9"), ("1", "11"), ("1", "10")],
    ]
    for r in range(4):
        for c in range(4):
            cx, cy = gx + c * cw, gy + r * ch
            v, m = grid[r][c]
            bg = PAL["ochre_bg"] if v == "X" else PAL["card"]
            b.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="{bg}" stroke="{PAL["border_strong"]}" stroke-width="1.3"/>')
            b.append(_txt(cx + 7, cy + 15, f"m{m}", size=9.2, color=PAL["muted"], mono=True))
            vc = PAL["ochre"] if v == "X" else (PAL["ink"] if v == "1" else PAL["muted"])
            b.append(_txt(cx + cw / 2, cy + ch / 2 + 7, v, size=19, color=vc, bold=(v != "0"), mono=True, anchor="middle"))

    # 1) Corner Wrap-Around Quad: m0 (0,0), m2 (0,3), m8 (3,0), m10 (3,3) -> moss dashed corner brackets
    corners = [
        (gx + 6, gy + 6, gx + cw - 12, gy + ch - 12),
        (gx + 3 * cw + 12, gy + 6, gx + 4 * cw - 6, gy + ch - 12),
        (gx + 6, gy + 3 * ch + 12, gx + cw - 12, gy + 4 * ch - 6),
        (gx + 3 * cw + 12, gy + 3 * ch + 12, gx + 4 * cw - 6, gy + 4 * ch - 6),
    ]
    for x1, y1, x2, y2 in corners:
        b.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" rx="10" fill="{PAL["moss_bg"]}" fill-opacity="0.35" stroke="{PAL["moss"]}" stroke-width="2.2" stroke-dasharray="5,3"/>')

    # 2) Top-Bottom Wrap Quad: m3,m2 (row 0, cols 2-3) & m11,m10 (row 3, cols 2-3) -> clay open-edge U-caps
    tb_x = gx + 2 * cw + 6
    tb_w = 2 * cw - 12
    b.append(f'<path d="M {tb_x},{gy} L {tb_x},{gy+ch-8} Q {tb_x},{gy+ch-2} {tb_x+8},{gy+ch-2} L {tb_x+tb_w-8},{gy+ch-2} Q {tb_x+tb_w},{gy+ch-2} {tb_x+tb_w},{gy+ch-8} L {tb_x+tb_w},{gy}" fill="{PAL["clay_bg"]}" fill-opacity="0.32" stroke="{PAL["clay"]}" stroke-width="2.4"/>')
    b.append(f'<path d="M {tb_x},{gy+4*ch} L {tb_x},{gy+3*ch+8} Q {tb_x},{gy+3*ch+2} {tb_x+8},{gy+3*ch+2} L {tb_x+tb_w-8},{gy+3*ch+2} Q {tb_x+tb_w},{gy+3*ch+2} {tb_x+tb_w},{gy+3*ch+8} L {tb_x+tb_w},{gy+4*ch}" fill="{PAL["clay_bg"]}" fill-opacity="0.32" stroke="{PAL["clay"]}" stroke-width="2.4"/>')

    # 3) Don't-Care Assisted Quad: m5,m7,m13(X),m15 (rows 1-2, cols 1-2) -> ochre solid rounded box
    b.append(f'<rect x="{gx+cw+8}" y="{gy+ch+8}" width="{2*cw-16}" height="{2*ch-16}" rx="14" fill="{PAL["ochre_bg"]}" fill-opacity="0.38" stroke="{PAL["ochre"]}" stroke-width="2.4"/>')

    b.append(_txt(312, 502, "Edges wrap top↔bottom and left↔right like a torus!", size=11, color=PAL["muted"], anchor="middle"))

    # Right Panel: Prime Implicants & SOP Extraction (x=560..924)
    b.append(_card(560, 98, 364, 420, "Wrap-Around & Don't Care Extraction", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))

    # Group 1
    b.append(rect_box(578, 144, 328, 76, fill=PAL["moss_bg"], stroke=PAL["moss"], rx=10))
    b.append(_txt(592, 166, "1. Corner Wrap Quad  {m0, m2, m8, m10}", size=11.5, color=PAL["moss"], bold=True))
    b.append(_txt(592, 186, "A & C change; B=0, D=0 stay constant", size=11, color=PAL["ink2"]))
    b.append(_pill(798, 188, 96, 24, "→  B'·D'", fill=PAL["card"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))

    # Group 2
    b.append(rect_box(578, 232, 328, 76, fill=PAL["clay_bg"], stroke=PAL["clay"], rx=10))
    b.append(_txt(592, 254, "2. Top–Bottom Wrap  {m3, m2, m11, m10}", size=11.5, color=PAL["clay"], bold=True))
    b.append(_txt(592, 274, "Row 00 wraps to Row 10; B=0, C=1 fixed", size=11, color=PAL["ink2"]))
    b.append(_pill(798, 276, 96, 24, "→  B'·C", fill=PAL["card"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))

    # Group 3
    b.append(rect_box(578, 320, 328, 84, fill=PAL["ochre_bg"], stroke=PAL["ochre"], rx=10))
    b.append(_txt(592, 342, "3. Don't Care (X) Quad  {m5, m7, m13*, m15}", size=11.5, color=PAL["ochre"], bold=True))
    b.append(_txt(592, 362, "Use m13(X)=1 to expand Pair → Quad!", size=11, color=PAL["ink2"]))
    b.append(_txt(592, 382, "Ignore m4(X)=0 (does not enlarge group)", size=10.5, color=PAL["muted"]))
    b.append(_pill(808, 370, 86, 24, "→  B·D", fill=PAL["card"], stroke=PAL["ochre"], color=PAL["ochre"], size=11.5))

    # Final SOP Box
    b.append(rect_box(578, 420, 328, 82, fill=PAL["slate_bg"], stroke=PAL["slate"], rx=10))
    b.append(_txt(742, 444, "Final Minimized SOP Expression", size=11.5, color=PAL["slate"], bold=True, anchor="middle"))
    b.append(_txt(742, 474, "F = B'D' + B'C + BD", size=16.5, color=PAL["ink"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(742, 494, "Reduced from 10 minterms to 3 product terms", size=10.5, color=PAL["muted"], anchor="middle"))

    svg = wrap_svg("ELC-2.5", "4-Variable K-Map: Wrap-Around & Don't Cares", "Toroidal corner quad, top-bottom edge wrap quad, and strategic Don't Care (X) optimization", "\n  ".join(b))
    return _meta(
        "elec-kmap-4-var-wrap", "sub-elec", "sub-elec-u2", "ELC-2.5",
        "4-Variable K-Map with Wrap-Around & Don't Cares",
        "4-variable Karnaugh Map demonstrating corner wrap-around quad (B'D'), top-bottom wrap quad (B'C), and selective Don't Care (X) inclusion for minimal SOP synthesis.",
        ["k-map", "4-variable", "wrap-around", "dont-care", "sop"],
        svg,
    )


def _d09_ic_74xx_pinouts():
    b = []
    quad_left = [(1, "1A"), (2, "1B"), (3, "1Y"), (4, "2A"), (5, "2B"), (6, "2Y"), (7, "GND")]
    quad_right = [(14, "VCC"), (13, "4B"), (12, "4A"), (11, "4Y"), (10, "3B"), (9, "3A"), (8, "3Y")]
    hex_left = [(1, "1A"), (2, "1Y"), (3, "2A"), (4, "2Y"), (5, "3A"), (6, "3Y"), (7, "GND")]
    hex_right = [(14, "VCC"), (13, "6A"), (12, "6Y"), (11, "5A"), (10, "5Y"), (9, "4A"), (8, "4Y")]

    # Row 1: IC 7400 (NAND), IC 7404 (NOT), IC 7408 (AND)
    row1 = [
        (36, "IC 7400 — Quad 2-In NAND", "7400", quad_left, quad_right, PAL["ochre_bg"], PAL["ochre"]),
        (338, "IC 7404 — Hex Inverter (NOT)", "7404", hex_left, hex_right, PAL["clay_bg"], PAL["clay"]),
        (640, "IC 7408 — Quad 2-In AND", "7408", quad_left, quad_right, PAL["moss_bg"], PAL["moss"]),
    ]
    for cx, title, chip_lbl, lp, rp, hf, hc in row1:
        b.append(_card(cx, 96, 284, 206, title, hdr_fill=hf, hdr_color=hc, rx=11))
        b.append(dip_ic(cx + 94, 134, 96, 156, chip_lbl, lp, rp))

    # Row 2: IC 7432 (OR), IC 7486 (XOR), Lab #1 Pinout Rules
    row2 = [
        (36, "IC 7432 — Quad 2-In OR", "7432", quad_left, quad_right, PAL["slate_bg"], PAL["slate"]),
        (338, "IC 7486 — Quad 2-In XOR", "7486", quad_left, quad_right, PAL["moss_bg"], PAL["moss"]),
    ]
    for cx, title, chip_lbl, lp, rp, hf, hc in row2:
        b.append(_card(cx, 314, 284, 206, title, hdr_fill=hf, hdr_color=hc, rx=11))
        b.append(dip_ic(cx + 94, 352, 96, 156, chip_lbl, lp, rp))

    # Bottom-Right Lab #1 Rules Card
    b.append(_card(640, 314, 284, 206, "Lab #1 TTL Breadboard Rules", hdr_fill=PAL["rail"], hdr_color=PAL["ink"], rx=11))
    b.append(_pill(656, 354, 252, 26, "Pin 14 = +5V VCC  |  Pin 7 = GND", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))
    b.append(_txt(656, 400, "• Notch at top: Pin 1 is top-left dot.", size=11, color=PAL["ink2"]))
    b.append(_txt(656, 420, "• Count counter-clockwise 1→7→8→14.", size=11, color=PAL["ink2"]))
    b.append(_txt(656, 440, "• 7400, 7408, 7432, 7486 share the", size=11, color=PAL["ink2"]))
    b.append(_txt(656, 456, "  same quad pinout (Note: 7402 NOR", size=11, color=PAL["clay"], bold=True))
    b.append(_txt(656, 472, "  has output on Pin 1!).", size=11, color=PAL["clay"], bold=True))
    b.append(_txt(656, 498, "• TTL Logic: HIGH ≥ 2.0V, LOW ≤ 0.8V", size=10.5, color=PAL["muted"], mono=True))

    svg = wrap_svg("ELC-2.6", "74xx Series 14-Pin DIP IC Pinout Atlas", "Authentic TTL pinouts for IC 7400 (NAND), 7404 (NOT), 7408 (AND), 7432 (OR), and 7486 (XOR) — Lab #1", "\n  ".join(b))
    return _meta(
        "elec-ic-74xx-pinouts", "sub-elec", "sub-elec-u2", "ELC-2.6",
        "74xx Series 14-Pin DIP IC Pinout Atlas (Lab #1)",
        "Authentic 14-pin Dual In-line Package (DIP) pinout atlas for standard TTL logic gate ICs (7400, 7404, 7408, 7432, 7486) highlighting Pin 14 (+5V VCC) and Pin 7 (GND).",
        ["ic-pinouts", "74xx", "7400", "7404", "7408", "7432", "7486", "lab-1"],
        svg,
    )


def _d10_half_full_adder():
    b = []
    # Left Card: Half Adder (x=36..374)
    b.append(_card(36, 98, 338, 420, "Half Adder (2 Inputs → Sum, Carry)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Inputs A, B
    b.append(_txt(68, 166, "A", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(68, 194, "B", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(78, 162), (144, 162)], color=PAL["ink2"]))
    b.append(_wire([(78, 190), (144, 190)], color=PAL["ink2"]))
    # Taps down to AND
    b.append(_dot(102, 162, 3.5, PAL["ink2"]))
    b.append(_dot(118, 190, 3.5, PAL["ink2"]))
    b.append(_wire([(102, 162), (102, 232), (144, 232)], color=PAL["ink2"]))
    b.append(_wire([(118, 190), (118, 250), (144, 250)], color=PAL["ink2"]))
    # XOR + AND
    b.append(logic_gate("XOR", 144, 150, scale=0.9))
    b.append(logic_gate("AND", 144, 220, scale=0.9))
    b.append(_wire([(212, 172), (264, 172)], color=PAL["moss"], width=2.2))
    b.append(_wire([(211, 242), (264, 242)], color=PAL["clay"], width=2.2))
    b.append(_txt(272, 176, "S = A ⊕ B", size=11.5, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(272, 246, "C = A · B", size=11.5, color=PAL["clay"], bold=True, mono=True))

    # Truth Table
    b.append(table_svg(
        64, 300, [56, 56, 84, 84],
        ["A", "B", "Sum (S)", "Carry (C)"],
        [["0", "0", "0", "0"], ["0", "1", "1", "0"], ["1", "0", "1", "0"], ["1", "1", "0", "1"]],
        row_h=30,
        header_fill=PAL["moss_bg"],
    ))
    b.append(_txt(205, 488, "Limitation: Cannot accept Carry-In (Cin)", size=11, color=PAL["muted"], anchor="middle"))

    # Right Card: Full Adder = 2 Half Adders + OR (x=390..924)
    b.append(_card(390, 98, 534, 420, "Full Adder = 2 Half Adders + 1 OR Gate (Lab #3)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))

    # Dashed HA1 and HA2 bounding boxes
    b.append(f'<rect x="454" y="142" width="142" height="168" rx="10" fill="{PAL["moss_bg"]}" fill-opacity="0.35" stroke="{PAL["moss"]}" stroke-width="1.5" stroke-dasharray="5,4"/>')
    b.append(_txt(525, 158, "Half Adder 1", size=10.8, color=PAL["moss"], bold=True, anchor="middle"))
    b.append(f'<rect x="628" y="142" width="142" height="168" rx="10" fill="{PAL["slate_bg"]}" fill-opacity="0.35" stroke="{PAL["slate"]}" stroke-width="1.5" stroke-dasharray="5,4"/>')
    b.append(_txt(699, 158, "Half Adder 2", size=10.8, color=PAL["slate"], bold=True, anchor="middle"))

    # Inputs A, B, Cin
    b.append(_txt(422, 184, "A", size=12, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(422, 202, "B", size=12, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(422, 336, "Cin", size=12, color=PAL["clay"], bold=True, mono=True, anchor="end"))

    # HA1 gates (scale 0.8 -> inputs dy=11,27; out dx=61,dy=19)
    b.append(_wire([(430, 180), (484, 180)], color=PAL["ink2"]))
    b.append(_wire([(430, 196), (484, 196)], color=PAL["ink2"]))
    b.append(_dot(464, 180, 3, PAL["ink2"]))
    b.append(_dot(472, 196, 3, PAL["ink2"]))
    b.append(_wire([(464, 180), (464, 250), (484, 250)], color=PAL["ink2"]))
    b.append(_wire([(472, 196), (472, 266), (484, 266)], color=PAL["ink2"]))
    b.append(logic_gate("XOR", 484, 169, scale=0.8))
    b.append(logic_gate("AND", 484, 239, scale=0.8))

    # HA1 Sum -> HA2 top input
    b.append(_wire([(545, 188), (664, 188)], color=PAL["moss"], width=2))
    b.append(_txt(610, 180, "A⊕B", size=10, color=PAL["moss"], bold=True, mono=True, anchor="middle"))

    # Cin routed to HA2 bottom input
    b.append(_wire([(430, 332), (610, 332), (610, 204), (664, 204)], color=PAL["clay"], width=2))

    # Taps inside HA2 to AND2
    b.append(_dot(642, 188, 3, PAL["moss"]))
    b.append(_dot(650, 204, 3, PAL["clay"]))
    b.append(_wire([(642, 188), (642, 250), (664, 250)], color=PAL["moss"]))
    b.append(_wire([(650, 204), (650, 266), (664, 266)], color=PAL["clay"]))
    b.append(logic_gate("XOR", 664, 177, scale=0.8))
    b.append(logic_gate("AND", 664, 239, scale=0.8))

    # Final Sum output
    b.append(_wire([(725, 196), (866, 196)], color=PAL["moss"], width=2.3))
    b.append(_txt(874, 200, "Sum", size=12.5, color=PAL["moss"], bold=True, mono=True))

    # Final OR gate for Cout
    b.append(_wire([(724, 258), (796, 258), (796, 272), (812, 272)], color=PAL["clay"], width=1.9))
    b.append(_wire([(544, 258), (576, 258), (576, 294), (796, 294), (796, 288), (812, 288)], color=PAL["clay"], width=1.9))
    b.append(logic_gate("OR", 812, 261, scale=0.8))
    b.append(_wire([(873, 280), (904, 280)], color=PAL["clay"], width=2.3))
    b.append(_txt(888, 268, "Cout", size=12, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # Bottom Equations Box
    b.append(rect_box(408, 366, 498, 134, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(424, 392, "Full Adder Boolean Equations (Lab #3 ICs: 7486, 7408, 7432):", size=11.5, color=PAL["slate"], bold=True))
    b.append(_pill(424, 406, 466, 30, "Sum  =  A ⊕ B ⊕ Cin", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=12.5))
    b.append(_pill(424, 444, 466, 30, "Cout =  A·B  +  Cin · (A ⊕ B)   =   AB + BCin + ACin", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))
    b.append(_txt(424, 492, "Requires: 2× XOR (7486), 2× AND (7408), 1× OR (7432)", size=10.8, color=PAL["muted"]))

    svg = wrap_svg("ELC-3.1", "Half Adder & Full Adder Circuits", "Gate-level Half Adder and 2-HA + OR Full Adder with Boolean equations (Lab #3)", "\n  ".join(b))
    return _meta(
        "elec-half-full-adder", "sub-elec", "sub-elec-u3", "ELC-3.1",
        "Half Adder & Full Adder (Lab #3)",
        "Gate-level Half Adder (XOR + AND) and Full Adder constructed from two Half Adders and an OR gate, complete with truth table and Sum/Carry Boolean equations.",
        ["half-adder", "full-adder", "combinational-logic", "lab-3", "7486", "7408", "7432"],
        svg,
    )


def _d11_half_full_subtractor():
    b = []
    # Left Card: Half Subtractor
    b.append(_card(36, 98, 344, 420, "Half Subtractor (A − B)", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    b.append(_txt(64, 166, "A", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(64, 194, "B", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_wire([(74, 162), (168, 162)], color=PAL["ink2"]))
    b.append(_wire([(74, 190), (168, 190)], color=PAL["ink2"]))
    # Tap A -> NOT -> AND; B -> AND
    b.append(_dot(94, 162, 3.5, PAL["ink2"]))
    b.append(_dot(110, 190, 3.5, PAL["ink2"]))
    b.append(_wire([(94, 162), (94, 232), (112, 232)], color=PAL["ink2"]))
    b.append(logic_gate("NOT", 112, 217, scale=0.62))
    b.append(_wire([(158, 232), (174, 232)], color=PAL["clay"]))
    b.append(_wire([(110, 190), (110, 250), (174, 250)], color=PAL["ink2"]))
    b.append(logic_gate("XOR", 168, 150, scale=0.85))
    b.append(logic_gate("AND", 174, 220, scale=0.85))
    b.append(_wire([(233, 170), (274, 170)], color=PAL["moss"], width=2.2))
    b.append(_wire([(237, 240), (274, 240)], color=PAL["clay"], width=2.2))
    b.append(_txt(280, 174, "D = A⊕B", size=11.5, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(280, 244, "Bo = A'B", size=11.5, color=PAL["clay"], bold=True, mono=True))

    b.append(table_svg(
        60, 298, [56, 56, 90, 94],
        ["A", "B", "Diff (D)", "Borrow (Bo)"],
        [["0", "0", "0", "0"], ["0", "1", "1", "1"], ["1", "0", "1", "0"], ["1", "1", "0", "0"]],
        row_h=30,
        header_fill=PAL["clay_bg"],
    ))
    b.append(_txt(208, 488, "Borrow = 1 ONLY when A = 0 and B = 1", size=11, color=PAL["clay"], bold=True, anchor="middle"))

    # Right Card: Full Subtractor (2 HS + OR)
    b.append(_card(396, 98, 528, 420, "Full Subtractor = 2 Half Subtractors + OR Gate", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    # Block-level clean architecture of 2 HS + OR so there is zero wire clutter
    b.append(rect_box(468, 160, 134, 108, "Half\nSubtractor 1", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=10, title_size=13))
    b.append(rect_box(656, 160, 134, 108, "Half\nSubtractor 2", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=10, title_size=13))

    # Inputs A, B, Bin
    b.append(_txt(426, 192, "A", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(426, 242, "B", size=12.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(_txt(426, 304, "Bin", size=12.5, color=PAL["clay"], bold=True, mono=True, anchor="end"))
    b.append(arrow(434, 188, 466, 188, color=PAL["ink2"]))
    b.append(arrow(434, 238, 466, 238, color=PAL["ink2"]))
    # HS1 D1 -> HS2 top
    b.append(arrow(602, 188, 654, 188, color=PAL["moss"], marker="arr-moss", label="A⊕B", label_dy=-8))
    # Bin -> HS2 bottom
    b.append(_wire([(434, 300), (626, 300), (626, 238), (656, 238)], color=PAL["clay"], width=2))
    # HS2 Diff out
    b.append(arrow(790, 188, 864, 188, color=PAL["moss"], marker="arr-moss"))
    b.append(_txt(872, 192, "Diff", size=12.5, color=PAL["moss"], bold=True, mono=True))

    # HS1 B1 & HS2 B2 -> OR -> Bout
    b.append(_wire([(602, 244), (618, 244), (618, 334), (806, 334)], color=PAL["clay"], width=2))
    b.append(_txt(634, 326, "B1 = A'B", size=10, color=PAL["clay"], bold=True, mono=True))
    b.append(_wire([(790, 244), (800, 244), (800, 318), (806, 318)], color=PAL["clay"], width=2))
    b.append(_txt(798, 294, "B2", size=10, color=PAL["clay"], bold=True, mono=True, anchor="end"))
    b.append(logic_gate("OR", 806, 307, scale=0.8))
    b.append(_wire([(867, 326), (904, 326)], color=PAL["clay"], width=2.2))
    b.append(_txt(888, 314, "Bout", size=12, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # Bottom Equations & Adder vs Subtractor note
    b.append(rect_box(414, 372, 492, 128, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(430, 396, "Full Subtractor Boolean Equations:", size=11.5, color=PAL["slate"], bold=True))
    b.append(_pill(430, 408, 460, 28, "Diff  =  A ⊕ B ⊕ Bin   (Identical to Full Adder Sum)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.2))
    b.append(_pill(430, 444, 460, 28, "Bout  =  A'·B  +  Bin · (A ⊕ B)'", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))
    b.append(_txt(430, 490, "Key Difference vs Adder: Invert minuend A (IC 7404) before AND.", size=11, color=PAL["muted"]))

    svg = wrap_svg("ELC-3.2", "Half Subtractor & Full Subtractor", "Gate-level Half Subtractor and cascaded Full Subtractor with Diff and Borrow Boolean equations", "\n  ".join(b))
    return _meta(
        "elec-half-full-subtractor", "sub-elec", "sub-elec-u3", "ELC-3.2",
        "Half & Full Subtractor Circuits",
        "Half Subtractor (XOR + NOT + AND) and Full Subtractor built from two Half Subtractors plus an OR gate, showing Diff and Borrow-out equations.",
        ["half-subtractor", "full-subtractor", "combinational-logic", "borrow"],
        svg,
    )


def _d12_nibble_adder_subtractor():
    b = []
    # Mode Rail M at top
    b.append(_card(36, 98, 888, 316, "4-Bit Parallel Nibble Adder / Subtractor  (IC 7483 + 4× XOR IC 7486 — Lab #4)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Mode Input Box
    b.append(rect_box(52, 148, 126, 56, "Mode Pin M", "0=ADD | 1=SUB", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=9, title_size=12))
    # Shared horizontal Mode line across 4 XOR gates + down to Cin of 7483
    b.append(_wire([(178, 176), (882, 176)], color=PAL["clay"], width=2.2))
    b.append(_wire([(882, 176), (882, 318), (802, 318)], color=PAL["clay"], width=2.2))
    b.append(_txt(862, 308, "Cin = M", size=11, color=PAL["clay"], bold=True, mono=True, anchor="end"))

    # 4 Bit Columns: Bit 3, Bit 2, Bit 1, Bit 0
    xs = [250, 404, 558, 712]
    for i, cx in enumerate(xs):
        bit = 3 - i
        # B_i input to XOR
        b.append(_txt(cx - 8, 148, f"B{bit}", size=11.5, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
        b.append(_wire([(cx - 8, 154), (cx - 8, 198)], color=PAL["slate"], width=1.8))
        # M tap to XOR
        b.append(_dot(cx + 12, 176, 3.5, PAL["clay"]))
        b.append(_wire([(cx + 12, 176), (cx + 12, 198)], color=PAL["clay"], width=1.8))
        # Compact vertical XOR pill box (authentic 7486 quad XOR stage)
        b.append(rect_box(cx - 28, 198, 60, 32, f"XOR {bit}", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=8, title_size=11, mono=True))
        # Output to 7483 B_i pin
        b.append(arrow(cx + 2, 230, cx + 2, 266, color=PAL["ochre"]))
        # A_i direct to 7483
        b.append(_txt(cx - 52, 240, f"A{bit}", size=11.5, color=PAL["moss"], bold=True, mono=True, anchor="middle"))
        b.append(arrow(cx - 52, 246, cx - 52, 266, color=PAL["moss"], marker="arr-moss"))

    # Central IC 7483 4-Bit Parallel Adder Block
    b.append(rect_box(164, 268, 636, 86, "IC 7483  —  4-Bit Parallel Binary Adder", "Inputs: A3..A0,  (B3..B0 ⊕ M),  Cin = M   →   Outputs: S3..S0,  Cout (C4)", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=12, title_size=15))

    # Cout output left
    b.append(arrow(164, 318, 96, 318, color=PAL["clay"], marker="arr-clay"))
    b.append(_pill(48, 304, 52, 28, "Cout", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))

    # S3..S0 outputs bottom
    for i, cx in enumerate(xs):
        bit = 3 - i
        b.append(arrow(cx - 24, 354, cx - 24, 382, color=PAL["moss"], marker="arr-moss"))
        b.append(_pill(cx - 48, 382, 48, 24, f"S{bit}", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))

    # Bottom Mode Truth Table & Hardware Note (y=426..518)
    b.append(table_svg(
        36, 426, [84, 150, 120, 264],
        ["Mode M", "XOR Output (B⊕M)", "Carry-In Cin", "IC 7483 Operation"],
        [
            ["M = 0", "B ⊕ 0 = B (Unchanged)", "Cin = 0", "ADDITION:  S = A + B"],
            ["M = 1", "B ⊕ 1 = B' (1's Comp)", "Cin = 1 (+1)", "SUBTRACTION:  S = A + B' + 1 = A − B"],
        ],
        row_h=30,
        header_fill=PAL["moss_bg"],
    ))
    b.append(rect_box(668, 426, 256, 90, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=10))
    b.append(_txt(682, 448, "Lab #4 Breadboard ICs:", size=11.5, color=PAL["ochre"], bold=True))
    b.append(_txt(682, 468, "• IC 7483 (16-pin): VCC=5, GND=12", size=10.8, color=PAL["ink2"], mono=True))
    b.append(_txt(682, 486, "• IC 7486 (14-pin): VCC=14, GND=7", size=10.8, color=PAL["ink2"], mono=True))
    b.append(_txt(682, 504, "• Watch 7483 non-standard power!", size=10.5, color=PAL["clay"], bold=True))

    svg = wrap_svg("ELC-3.3", "4-Bit Nibble Adder / Subtractor", "Dual-mode arithmetic circuit using IC 7483 parallel adder and 4× XOR (IC 7486) controlled by Mode M", "\n  ".join(b))
    return _meta(
        "elec-nibble-adder-subtractor", "sub-elec", "sub-elec-u3", "ELC-3.3",
        "4-Bit Parallel Nibble Adder/Subtractor (Lab #4)",
        "4-bit controllable Adder/Subtractor combining IC 7483 and four IC 7486 XOR gates; Mode M=0 adds A+B while M=1 forms 2's complement A+B'+1.",
        ["adder-subtractor", "ic-7483", "ic-7486", "parallel-adder", "lab-4"],
        svg,
    )


def _d13_parity_gen_checker():
    b = []
    # Left Card: 4-Bit Parity Generator (x=36..440)
    b.append(_card(36, 98, 404, 322, "Transmitter: 4-Bit Even Parity Generator (Lab #5)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Inputs D3, D2, D1, D0
    dy = [164, 184, 248, 268]
    for idx, y in enumerate(dy):
        lbl = f"D{3-idx}"
        b.append(_txt(70, y + 4, lbl, size=12, color=PAL["ink"], bold=True, mono=True, anchor="end"))
        b.append(_wire([(78, y), (124, y)], color=PAL["ink2"]))
    # 2 first-stage XORs + 1 second-stage XOR (scale=0.85)
    b.append(logic_gate("XOR", 124, 152, scale=0.85))
    b.append(logic_gate("XOR", 124, 236, scale=0.85))
    b.append(_wire([(189, 172), (222, 172), (222, 204), (248, 204)], color=PAL["ink2"]))
    b.append(_wire([(189, 256), (222, 256), (222, 224), (248, 224)], color=PAL["ink2"]))
    b.append(logic_gate("XOR", 248, 193, scale=0.85))
    b.append(_wire([(313, 213), (356, 213)], color=PAL["moss"], width=2.2))
    b.append(_pill(358, 199, 68, 28, "P_even", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))

    # Odd parity tap via NOT
    b.append(_dot(324, 213, 3.5, PAL["moss"]))
    b.append(_wire([(324, 213), (324, 270), (244, 270), (244, 304), (272, 304)], color=PAL["clay"], width=1.8))
    b.append(logic_gate("NOT", 272, 288, scale=0.65))
    b.append(_wire([(320, 304), (358, 304)], color=PAL["clay"], width=2))
    b.append(_pill(358, 290, 68, 28, "P_odd", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))

    b.append(_pill(54, 344, 368, 26, "P_even = D3 ⊕ D2 ⊕ D1 ⊕ D0", fill=PAL["bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=11.5))
    b.append(_txt(238, 396, "Total 1s in (D3..D0 + P_even) is always EVEN", size=11, color=PAL["muted"], anchor="middle"))

    # Channel Arrow
    b.append(arrow(440, 232, 496, 232, color=PAL["ochre"], label="5 Bits", label_dy=-10, width=2.6))
    b.append(_txt(468, 254, "Channel", size=10.5, color=PAL["ochre"], bold=True, anchor="middle"))

    # Right Card: 5-Bit Parity Error Checker (x=498..924)
    b.append(_card(498, 98, 426, 322, "Receiver: 5-Bit Parity Error Checker", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    ry = [156, 174, 224, 242, 298]
    rlbls = ["D3", "D2", "D1", "D0", "P"]
    for idx, y in enumerate(ry):
        col = PAL["moss"] if idx == 4 else PAL["ink"]
        b.append(_txt(532, y + 4, rlbls[idx], size=11.5, color=col, bold=True, mono=True, anchor="end"))
        end_x = 568 if idx < 4 else 748
        b.append(_wire([(540, y), (end_x, y)], color=col if idx == 4 else PAL["ink2"]))
    # Stage 1 (2 XORs)
    b.append(logic_gate("XOR", 568, 145, scale=0.78))
    b.append(logic_gate("XOR", 568, 213, scale=0.78))
    # Stage 2 (1 XOR)
    b.append(_wire([(627, 164), (648, 164), (648, 190), (664, 190)], color=PAL["ink2"]))
    b.append(_wire([(627, 232), (648, 232), (648, 206), (664, 206)], color=PAL["ink2"]))
    b.append(logic_gate("XOR", 664, 179, scale=0.78))
    # Stage 3 (1 XOR with P)
    b.append(_wire([(723, 198), (748, 198), (748, 260), (764, 260)], color=PAL["ink2"]))
    b.append(_wire([(748, 298), (748, 276), (764, 276)], color=PAL["moss"]))
    b.append(logic_gate("XOR", 764, 249, scale=0.78))
    b.append(_wire([(823, 268), (850, 268)], color=PAL["clay"], width=2.2))
    b.append(_pill(852, 254, 58, 28, "PEC", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))

    b.append(_pill(516, 344, 190, 28, "PEC = 0 → Valid (No Err)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=10.5))
    b.append(_pill(716, 344, 192, 28, "PEC = 1 → 1-Bit Error!", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=10.5))
    b.append(_txt(711, 396, "Detects any odd number of bit flips (1, 3, 5 bits)", size=11, color=PAL["muted"], anchor="middle"))

    # Bottom Worked Example Strip
    b.append(_card(36, 434, 888, 84, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=12))
    b.append(_txt(54, 458, "Worked Example (Even Parity • IC 7486 / IC 74180 — Lab #5):", size=12, color=PAL["ochre"], bold=True))
    b.append(_pill(54, 472, 162, 32, "Data = 1011 (3 ones)", fill=PAL["card"], stroke=PAL["ink2"], color=PAL["ink"], size=11))
    b.append(arrow(220, 488, 254, 488, color=PAL["moss"], marker="arr-moss"))
    b.append(_pill(258, 472, 178, 32, "P_even = 1 → 10111", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))
    b.append(arrow(440, 488, 474, 488, color=PAL["clay"], marker="arr-clay"))
    b.append(_pill(478, 472, 194, 32, "Noise flips bit → 11111", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))
    b.append(arrow(676, 488, 710, 488, color=PAL["clay"], marker="arr-clay"))
    b.append(_pill(714, 472, 192, 32, "PEC = 1 (Error Flagged)", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11))

    svg = wrap_svg("ELC-3.4", "4-Bit Parity Generator & 5-Bit Error Checker", "XOR-tree even/odd parity generator at transmitter and 5-bit receiver parity error checker (Lab #5)", "\n  ".join(b))
    return _meta(
        "elec-parity-gen-checker", "sub-elec", "sub-elec-u3", "ELC-3.4",
        "Parity Generator & Error Checker (Lab #5)",
        "4-bit Even/Odd Parity Generator using a 3-XOR tree and corresponding 5-bit Receiver Parity Error Checker detecting single-bit transmission errors.",
        ["parity-generator", "parity-checker", "error-detection", "xor", "lab-5"],
        svg,
    )


def _d14_mux_4to1():
    b = []
    # Left Card: Gate-Level 4:1 MUX (x=36..576)
    b.append(_card(36, 98, 540, 344, "4:1 Multiplexer Gate-Level Circuit (AND–OR Structure)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Select rails S1, S1', S0, S0'
    rx = [110, 146, 186, 222]
    rlbls = ["S1", "S1'", "S0", "S0'"]
    rcols = [PAL["slate"], PAL["clay"], PAL["moss"], PAL["ochre"]]
    for x, lbl, col in zip(rx, rlbls, rcols):
        b.append(_txt(x, 148, lbl, size=11, color=col, bold=True, mono=True, anchor="middle"))
        b.append(_wire([(x, 154), (x, 412)], color=col, width=1.6))

    # Four 3-input AND gates (drawn cleanly as labeled D-gates)
    and_ys = [174, 234, 294, 354]
    sel_taps = [
        (146, 222, "I0"),  # S1' S0'
        (146, 186, "I1"),  # S1' S0
        (110, 222, "I2"),  # S1  S0'
        (110, 186, "I3"),  # S1  S0
    ]
    for idx, (ay, (t1, t2, din)) in enumerate(zip(and_ys, sel_taps)):
        # Data input line
        b.append(_txt(66, ay + 12, din, size=11.5, color=PAL["ink"], bold=True, mono=True, anchor="end"))
        b.append(_wire([(74, ay + 8), (284, ay + 8)], color=PAL["ink2"], width=1.7))
        # Tap lines from select rails
        b.append(_dot(t1, ay + 20, 3.2, PAL["ink"]))
        b.append(_wire([(t1, ay + 20), (284, ay + 20)], color=PAL["ink2"], width=1.4))
        b.append(_dot(t2, ay + 32, 3.2, PAL["ink"]))
        b.append(_wire([(t2, ay + 32), (284, ay + 32)], color=PAL["ink2"], width=1.4))
        # 3-in AND body
        b.append(f'<path d="M 284,{ay} L 312,{ay} A 20,20 0 0,1 312,{ay+40} L 284,{ay+40} Z" fill="{PAL["card"]}" stroke="{PAL["ink"]}" stroke-width="2"/>')
        b.append(_txt(302, ay + 24, "&", size=12, color=PAL["muted"], bold=True, mono=True, anchor="middle"))
        # Output wire to OR gate
        ox = 368 + (16 if idx in (1, 2) else 0)
        or_in_y = 266 + idx * 14
        b.append(_wire([(332, ay + 20), (ox, ay + 20), (ox, or_in_y), (434, or_in_y)], color=PAL["moss"], width=1.8))

    # 4-input OR gate
    b.append(f'<path d="M 426,252 Q 444,287 426,322 L 456,322 Q 486,322 500,287 Q 486,252 456,252 Z" fill="{PAL["card"]}" stroke="{PAL["ink"]}" stroke-width="2.2"/>')
    b.append(_wire([(500, 287), (536, 287)], color=PAL["moss"], width=2.4))
    b.append(_pill(534, 273, 32, 28, "Y", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=12.5))

    # Right Top: Trapezoid Block Symbol (x=592..924, y=98..264)
    b.append(_card(592, 98, 332, 166, "Standard Block Symbol (Lab #6)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    # Trapezoid
    b.append(f'<polygon points="700,142 796,162 796,216 700,236" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="2"/>')
    b.append(_txt(748, 186, "4:1", size=14, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(748, 204, "MUX", size=13, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    for i, ly in enumerate([154, 174, 194, 214]):
        b.append(_wire([(650, ly), (700, ly)], color=PAL["ink2"]))
        b.append(_txt(642, ly + 4, f"I{i}", size=11, color=PAL["ink"], bold=True, mono=True, anchor="end"))
    b.append(arrow(796, 189, 856, 189, color=PAL["moss"], marker="arr-moss"))
    b.append(_txt(866, 193, "Y (Out)", size=12, color=PAL["moss"], bold=True, mono=True))
    b.append(_wire([(732, 230), (732, 250)], color=PAL["clay"], width=2))
    b.append(_wire([(764, 224), (764, 250)], color=PAL["clay"], width=2))
    b.append(_txt(718, 258, "S1", size=11, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(756, 258, "S0", size=11, color=PAL["clay"], bold=True, mono=True))

    # Right Bottom: Select Truth Table (x=592..924, y=276..442)
    b.append(table_svg(
        592, 276, [76, 76, 180],
        ["S1", "S0", "Selected Output Y"],
        [
            ["0", "0", "Y = I0  (S1'·S0'·I0)"],
            ["0", "1", "Y = I1  (S1'·S0·I1)"],
            ["1", "0", "Y = I2  (S1·S0'·I2)"],
            ["1", "1", "Y = I3  (S1·S0·I3)"],
        ],
        row_h=33,
        header_fill=PAL["moss_bg"],
    ))

    # Bottom Equation Strip
    b.append(_card(36, 454, 888, 64, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=12))
    b.append(_txt(54, 480, "Output Equation:  Y = S1'S0'I0 + S1'S0I1 + S1S0'I2 + S1S0I3", size=12.5, color=PAL["ink"], bold=True, mono=True))
    b.append(_txt(54, 502, "Data Selector (Many-to-One)  •  Lab #6 ICs: IC 74153 (Dual 4:1 MUX), IC 74151 (8:1 MUX)  •  n Select lines choose 2ⁿ inputs.", size=11, color=PAL["ochre"]))

    svg = wrap_svg("ELC-3.5", "4:1 Multiplexer (Data Selector)", "Gate-level AND–OR implementation, standard trapezoid symbol, and select truth table (Lab #6)", "\n  ".join(b))
    return _meta(
        "elec-mux-4to1", "sub-elec", "sub-elec-u3", "ELC-3.5",
        "4:1 Multiplexer Circuit & Truth Table (Lab #6)",
        "4:1 Multiplexer AND–OR gate-level circuit, standard trapezoid block symbol, select truth table (S1, S0), and sum-of-products routing equation.",
        ["multiplexer", "mux", "4-to-1", "data-selector", "ic-74153", "lab-6"],
        svg,
    )


def _d15_demux_1to4():
    b = []
    # Left Card: 1:4 DEMUX Block & Routing Table (x=36..494)
    b.append(_card(36, 98, 458, 300, "1:4 Demultiplexer (Data Distributor — Lab #6)", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    # Inverted Trapezoid
    b.append(f'<polygon points="156,178 268,144 268,266 156,232" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="2.2"/>')
    b.append(_txt(214, 200, "1:4", size=14, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(214, 220, "DEMUX", size=13, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    # Data Input D
    b.append(arrow(72, 205, 154, 205, color=PAL["ink2"], width=2.3))
    b.append(_pill(44, 191, 30, 28, "D", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=12))
    # Select pins bottom
    b.append(_wire([(194, 244), (194, 274)], color=PAL["slate"], width=2))
    b.append(_wire([(230, 255), (230, 274)], color=PAL["slate"], width=2))
    b.append(_txt(194, 290, "S1", size=11.5, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(230, 290, "S0", size=11.5, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    # 4 Outputs Y0..Y3
    eqs = ["Y0 = S1'S0'·D", "Y1 = S1'S0·D", "Y2 = S1S0'·D", "Y3 = S1S0·D"]
    for i, (ly, eq) in enumerate(zip([162, 190, 218, 246], eqs)):
        b.append(arrow(268, ly, 326, ly, color=PAL["clay"], marker="arr-clay"))
        b.append(_txt(334, ly + 4, eq, size=11.2, color=PAL["ink"], bold=True, mono=True))

    # Mini Truth Strip inside left card
    b.append(rect_box(54, 308, 422, 74, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_txt(70, 330, "Active Route by Select Lines (All other outputs stay 0):", size=11, color=PAL["clay"], bold=True))
    b.append(_txt(70, 352, "00 → Y0 = D     |     01 → Y1 = D", size=11.5, color=PAL["ink"], mono=True))
    b.append(_txt(70, 372, "10 → Y2 = D     |     11 → Y3 = D", size=11.5, color=PAL["ink"], mono=True))

    # Right Card: MUX <-> DEMUX Communication Pipeline (x=510..924)
    b.append(_card(510, 98, 414, 300, "MUX → Channel → DEMUX Architecture", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    # MUX trapezoid
    b.append(f'<polygon points="560,162 632,182 632,238 560,258" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2"/>')
    b.append(_txt(594, 214, "MUX", size=12.5, color=PAL["moss"], bold=True, mono=True, anchor="middle"))
    for ly in [176, 198, 220, 242]:
        b.append(_wire([(526, ly), (560, ly)], color=PAL["moss"]))
    # Single shared transmission line
    b.append(arrow(632, 210, 796, 210, color=PAL["ochre"], label="1 Shared Wire", label_dy=-10, width=2.8))
    # DEMUX trapezoid
    b.append(f'<polygon points="800,182 872,162 872,258 800,238" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="2"/>')
    b.append(_txt(838, 214, "DMX", size=12.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    for ly in [176, 198, 220, 242]:
        b.append(_wire([(872, ly), (906, ly)], color=PAL["clay"]))
    # Synchronized Select Bus
    b.append(_wire([(596, 248), (596, 314), (836, 314), (836, 248)], color=PAL["slate"], width=2, dashed=True))
    b.append(_pill(646, 300, 140, 26, "Synced S1, S0", fill=PAL["slate_bg"], stroke=PAL["slate"], color=PAL["slate"], size=11))
    b.append(_txt(717, 354, "Time-Division Multiplexing (TDM):", size=11.5, color=PAL["ink"], bold=True, anchor="middle"))
    b.append(_txt(717, 374, "Cuts 4 parallel lines down to 1 serial channel.", size=11, color=PAL["muted"], anchor="middle"))

    # Bottom Comparison Table (y=412..520)
    b.append(table_svg(
        36, 412, [168, 360, 360],
        ["Attribute", "Multiplexer (MUX)", "Demultiplexer (DEMUX)"],
        [
            ["Mapping / Alias", "Many-to-One (2ⁿ : 1)  •  Data Selector", "One-to-Many (1 : 2ⁿ)  •  Data Distributor"],
            ["Role & Typical ICs", "Parallel → Serial  •  IC 74153 / 74151", "Serial → Parallel  •  IC 74139 / 74155"],
            ["Gate Structure", "AND gates feeding 1 shared OR gate", "AND gates only (acts like Decoder + Data)"],
        ],
        row_h=27,
        header_fill=PAL["moss_bg"],
    ))

    svg = wrap_svg("ELC-3.6", "1:4 Demultiplexer vs Multiplexer", "1:4 DEMUX data routing equations and end-to-end MUX–Channel–DEMUX architectural comparison (Lab #6)", "\n  ".join(b))
    return _meta(
        "elec-demux-1to4", "sub-elec", "sub-elec-u3", "ELC-3.6",
        "1:4 Demultiplexer & MUX Comparison (Lab #6)",
        "1:4 Demultiplexer architecture, routing equations (Y0–Y3), synchronized MUX–DEMUX TDM channel diagram, and side-by-side comparison table.",
        ["demultiplexer", "demux", "mux-vs-demux", "data-distributor", "lab-6"],
        svg,
    )


def _d16_bcd_7segment_7447():
    b = []
    # Left Card: 16-Pin DIP IC 7447 (x=36..302)
    b.append(_card(36, 98, 266, 420, "IC 7447 Pinout (16-Pin DIP)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    left_7447 = [(1, "B"), (2, "C"), (3, "LT'"), (4, "BI'"), (5, "RBI'"), (6, "D"), (7, "A"), (8, "GND")]
    right_7447 = [(16, "VCC"), (15, "f'"), (14, "g'"), (13, "a'"), (12, "b'"), (11, "c'"), (10, "d'"), (9, "e'")]
    b.append(dip_ic(122, 144, 94, 306, "7447", left_7447, right_7447))
    b.append(_txt(169, 476, "BCD Inputs: D(MSB) C B A(LSB)", size=10.5, color=PAL["slate"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(169, 496, "Active-LOW outputs (a'–g' = 0 ON)", size=10.5, color=PAL["clay"], bold=True, anchor="middle"))

    # Center Card: Authentic 7-Segment LED Display showing digit '5' (x=316..556)
    b.append(_card(316, 98, 240, 420, "7-Segment LED (Digit '5')", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    # Dark display bezel
    b.append(f'<rect x="352" y="148" width="168" height="252" rx="14" fill="#231F1D" stroke="{PAL["border_strong"]}" stroke-width="2"/>')
    # Helper for bevelled segments (lit = warm clay/coral, unlit = muted dark)
    ON = "#E05A36"
    OFF = "#3D3835"
    # Digit '5': a, f, g, c, d ON; b, e OFF
    segs = [
        # (name, points, is_on, label_x, label_y)
        ("a", "386,174 476,174 486,184 476,194 386,194 376,184", True, 431, 188),
        ("b", "480,196 490,186 500,196 500,260 490,270 480,260", False, 490, 232),
        ("c", "480,282 490,272 500,282 500,346 490,356 480,346", True, 490, 318),
        ("d", "386,354 476,354 486,364 476,374 386,374 376,364", True, 431, 368),
        ("e", "362,282 372,272 382,282 382,346 372,356 362,346", False, 372, 318),
        ("f", "362,196 372,186 382,196 382,260 372,270 362,260", True, 372, 232),
        ("g", "386,264 476,264 486,274 476,284 386,284 376,274", True, 431, 278),
    ]
    for name, pts, lit, lx, ly in segs:
        fl = ON if lit else OFF
        tc = "#FFFFFF" if lit else "#9E958E"
        b.append(f'<polygon points="{pts}" fill="{fl}" stroke="#1C1917" stroke-width="1.2"/>')
        b.append(_txt(lx, ly, name, size=11, color=tc, bold=True, mono=True, anchor="middle"))
    b.append(f'<circle cx="508" cy="368" r="6" fill="{OFF}" stroke="#57534E"/>')
    b.append(_txt(508, 386, "dp", size=9.5, color="#A8A29E", mono=True, anchor="middle"))

    b.append(_pill(334, 416, 204, 28, "BCD = 0101₂ → Digit 5", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))
    b.append(_txt(436, 466, "Common Anode (+5V) via 330Ω", size=11, color=PAL["ink2"], bold=True, anchor="middle"))
    b.append(_txt(436, 486, "ON: a, f, g, c, d (=0)  |  OFF: b, e (=1)", size=10.5, color=PAL["muted"], mono=True, anchor="middle"))

    # Right Card: Active-Low Segment Truth Table (x=570..924)
    b.append(_card(570, 98, 354, 420, "Active-Low 7447 Truth Table (0 = LED ON)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    rows_7447 = [
        ["0", "0000", "0", "0", "0", "0", "0", "0", "1"],
        ["1", "0001", "1", "0", "0", "1", "1", "1", "1"],
        ["2", "0010", "0", "0", "1", "0", "0", "1", "0"],
        ["3", "0011", "0", "0", "0", "0", "1", "1", "0"],
        ["4", "0100", "1", "0", "0", "1", "1", "0", "0"],
        ["5", "0101", "0", "1", "0", "0", "1", "0", "0"],
        ["6", "0110", "1", "1", "0", "0", "0", "0", "0"],
        ["7", "0111", "0", "0", "0", "1", "1", "1", "1"],
        ["8", "1000", "0", "0", "0", "0", "0", "0", "0"],
        ["9", "1001", "0", "0", "0", "1", "1", "0", "0"],
    ]
    b.append(table_svg(
        584, 140, [42, 62, 32, 32, 32, 32, 32, 32, 32],
        ["Dec", "DCBA", "a", "b", "c", "d", "e", "f", "g"],
        rows_7447,
        row_h=28,
        header_fill=PAL["moss_bg"],
    ))
    b.append(_pill(584, 464, 326, 36, "Lab #7: 7447 → Common Anode  |  7448 → Common Cathode", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], mono=False, size=10.8))

    svg = wrap_svg("ELC-3.7", "BCD to 7-Segment Decoder (IC 7447)", "16-pin IC 7447 pinout driving a Common-Anode 7-segment LED display with active-low segment table (Lab #7)", "\n  ".join(b))
    return _meta(
        "elec-bcd-7segment-7447", "sub-elec", "sub-elec-u3", "ELC-3.7",
        "BCD-to-7-Segment Decoder & LED (IC 7447, Lab #7)",
        "Authentic 16-pin DIP IC 7447 pinout driving a Common-Anode 7-segment LED (segments a–g lit for digit '5') with complete active-low BCD segment truth table.",
        ["bcd", "7-segment", "ic-7447", "decoder", "common-anode", "lab-7"],
        svg,
    )


def _d17_decoder_74138_encoder():
    b = []
    # Left Card: 3:8 Decoder (IC 74138)
    b.append(_card(36, 98, 434, 420, "3:8 Line Decoder — IC 74138 (Lab #7)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Main block
    b.append(rect_box(164, 148, 168, 224, "IC 74138\n3:8 Decoder\n\nActive-LOW\nY0' – Y7'", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=12, title_size=13.5))
    # 3 Select Inputs A, B, C
    for lbl, y in [("C (MSB)", 182), ("B", 214), ("A (LSB)", 246)]:
        b.append(_txt(116, y + 4, lbl, size=11, color=PAL["ink"], bold=True, mono=True, anchor="end"))
        b.append(arrow(122, y, 162, y, color=PAL["ink2"]))
    # 3 Enable Pins G1, G2A', G2B'
    b.append(_txt(116, 294, "G1 (=1)", size=10.8, color=PAL["moss"], bold=True, mono=True, anchor="end"))
    b.append(arrow(122, 290, 162, 290, color=PAL["moss"], marker="arr-moss"))
    for lbl, y in [("G2A' (=0)", 320), ("G2B' (=0)", 348)]:
        b.append(_txt(110, y + 4, lbl, size=10.5, color=PAL["clay"], bold=True, mono=True, anchor="end"))
        b.append(_wire([(116, y), (154, y)], color=PAL["clay"]))
        b.append(f'<circle cx="159" cy="{y}" r="4.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2"/>')

    # 8 Active-Low Outputs Y0'..Y7'
    for i in range(8):
        oy = 164 + i * 26
        b.append(f'<circle cx="337" cy="{oy}" r="4" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')
        b.append(_wire([(341, oy), (392, oy)], color=PAL["clay"] if i == 5 else PAL["ink2"], width=2.2 if i == 5 else 1.5))
        tag = f"Y{i}' (LOW)" if i == 5 else f"Y{i}'"
        b.append(_txt(398, oy + 4, tag, size=10.8, color=PAL["clay"] if i == 5 else PAL["ink2"], bold=(i == 5), mono=True))

    b.append(rect_box(54, 392, 398, 108, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(70, 416, "Enable Condition (All 3 required):", size=11.5, color=PAL["moss"], bold=True))
    b.append(_pill(70, 428, 366, 26, "G1 = 1  AND  G2A' = 0  AND  G2B' = 0", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))
    b.append(_txt(70, 474, "Example: CBA = 101₂ (5) → ONLY Y5' = 0, others = 1", size=11, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(70, 492, "Used for memory chip-select & minterm generation.", size=10.5, color=PAL["muted"]))

    # Right Card: 8:3 / Decimal-to-BCD Priority Encoder (Lab #8)
    b.append(_card(490, 98, 434, 420, "8:3 / Decimal-to-BCD Priority Encoder (Lab #8)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    b.append(rect_box(616, 148, 168, 224, "8:3 Priority\nEncoder\n\nIC 74148 (8:3)\nIC 74147 (10:4)", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=12, title_size=13))
    # 8 Inputs D0..D7
    for i in range(8):
        iy = 164 + i * 26
        hi = (i == 7)
        b.append(_txt(556, iy + 4, f"D{i}" + (" (Top)" if hi else ""), size=10.5, color=PAL["clay"] if hi else PAL["ink2"], bold=hi, mono=True, anchor="end"))
        b.append(arrow(562, iy, 614, iy, color=PAL["clay"] if hi else PAL["ink2"]))
    # 3 Binary Outputs A2, A1, A0 + Valid
    outs = [("A2 (MSB)", 196, PAL["slate"]), ("A1", 236, PAL["slate"]), ("A0 (LSB)", 276, PAL["slate"]), ("GS (Valid)", 330, PAL["ochre"])]
    for lbl, oy, col in outs:
        b.append(arrow(784, oy, 832, oy, color=col, marker="arr-slate" if col == PAL["slate"] else "arr"))
        b.append(_txt(838, oy + 4, lbl, size=11, color=col, bold=True, mono=True))

    b.append(rect_box(508, 392, 398, 108, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(524, 414, "8:3 Encoder Equations (Priority: D7 > D6 > ... > D0):", size=11, color=PAL["slate"], bold=True))
    b.append(_txt(524, 436, "A2 = D4 + D5 + D6 + D7", size=11, color=PAL["ink"], mono=True))
    b.append(_txt(524, 454, "A1 = D2 + D3 + D6 + D7", size=11, color=PAL["ink"], mono=True))
    b.append(_txt(524, 472, "A0 = D1 + D3 + D5 + D7", size=11, color=PAL["ink"], mono=True))
    b.append(_txt(524, 492, "Priority rule resolves simultaneous active inputs cleanly.", size=10.5, color=PAL["muted"]))

    svg = wrap_svg("ELC-3.8", "3:8 Decoder (IC 74138) & Priority Encoder", "Active-low 3:8 line decoder with enable logic vs 8:3 / Decimal-to-BCD priority encoder (Labs #7–#8)", "\n  ".join(b))
    return _meta(
        "elec-decoder-74138-encoder", "sub-elec", "sub-elec-u3", "ELC-3.8",
        "3:8 Decoder (IC 74138) & Priority Encoder (Labs #7–#8)",
        "Side-by-side architecture of the IC 74138 3:8 active-low decoder (G1, G2A', G2B' enables) and 8:3 / Decimal-to-BCD priority encoder (IC 74147/74148) with Boolean equations.",
        ["decoder", "encoder", "ic-74138", "priority-encoder", "ic-74147", "lab-7", "lab-8"],
        svg,
    )


def _d18_comparator_7485():
    b = []
    # Left Card: 1-Bit & 2-Bit Magnitude Comparator (x=36..440)
    b.append(_card(36, 98, 404, 420, "1-Bit & 2-Bit Magnitude Comparator", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Clean 1-Bit Gate Circuit
    b.append(_txt(70, 166, "A", size=12, color=PAL["moss"], bold=True, mono=True, anchor="end"))
    b.append(_txt(70, 294, "B", size=12, color=PAL["slate"], bold=True, mono=True, anchor="end"))
    # Vertical rails for A, A', B, B'
    b.append(_wire([(78, 162), (186, 162)], color=PAL["moss"], width=1.8))
    b.append(_wire([(78, 290), (186, 290)], color=PAL["slate"], width=1.8))
    # Top AND: A > B = A·B'
    b.append(_dot(110, 162, 3, PAL["moss"]))
    b.append(_wire([(110, 162), (110, 224), (186, 224)], color=PAL["moss"]))
    b.append(_dot(126, 290, 3, PAL["slate"]))
    b.append(_wire([(126, 290), (126, 240), (186, 240)], color=PAL["slate"]))
    # Bubbles for A·B' and A'·B
    b.append(_wire([(144, 290), (144, 178), (176, 178)], color=PAL["slate"]))
    b.append(f'<circle cx="181" cy="178" r="4.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')
    b.append(_wire([(94, 162), (94, 274), (176, 274)], color=PAL["moss"]))
    b.append(f'<circle cx="181" cy="274" r="4.5" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')

    b.append(logic_gate("AND", 186, 151, scale=0.8))
    b.append(logic_gate("XNOR", 186, 213, scale=0.8))
    b.append(logic_gate("AND", 186, 263, scale=0.8))

    b.append(_wire([(246, 170), (290, 170)], color=PAL["moss"], width=2))
    b.append(_wire([(252, 232), (290, 232)], color=PAL["ochre"], width=2))
    b.append(_wire([(246, 282), (290, 282)], color=PAL["clay"], width=2))
    b.append(_pill(294, 157, 128, 26, "A > B  =  A·B'", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))
    b.append(_pill(294, 219, 128, 26, "A = B  =  A ⊙ B", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], size=11))
    b.append(_pill(294, 269, 128, 26, "A < B  =  A'·B", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))

    # 2-Bit Equations Box
    b.append(rect_box(54, 336, 368, 164, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(70, 360, "2-Bit Comparator Equations (let xᵢ = Aᵢ ⊙ Bᵢ):", size=11.2, color=PAL["moss"], bold=True))
    b.append(_txt(70, 386, "A = B  :  x1 · x0", size=11.5, color=PAL["ochre"], bold=True, mono=True))
    b.append(_txt(70, 412, "A > B  :  A1·B1'  +  x1 · A0·B0'", size=11.5, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(70, 438, "A < B  :  A1'·B1  +  x1 · A0'·B0", size=11.5, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(70, 468, "Compare MSB (bit 1) first; only if equal (x1=1)", size=10.8, color=PAL["muted"]))
    b.append(_txt(70, 486, "does the LSB (bit 0) decide the result.", size=10.8, color=PAL["muted"]))

    # Right Card: 4-Bit IC 7485 Cascading to 8-Bit (x=456..924)
    b.append(_card(456, 98, 468, 420, "4-Bit IC 7485 Cascading (8-Bit Expansion)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))

    # Chip 1 (Low Nibble)
    b.append(rect_box(522, 166, 146, 178, "IC 7485 #1\nLow Nibble\n\nA3..A0 vs B3..B0", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=10, title_size=12.5))
    # Chip 2 (High Nibble)
    b.append(rect_box(730, 166, 146, 178, "IC 7485 #2\nHigh Nibble\n\nA7..A4 vs B7..B4", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=10, title_size=12.5))

    # Top bus inputs
    b.append(arrow(574, 140, 574, 164, color=PAL["ink2"], label="A3..0", label_dx=-22, label_dy=-4))
    b.append(arrow(618, 140, 618, 164, color=PAL["ink2"], label="B3..0", label_dx=22, label_dy=-4))
    b.append(arrow(782, 140, 782, 164, color=PAL["ink2"], label="A7..4", label_dx=-22, label_dy=-4))
    b.append(arrow(826, 140, 826, 164, color=PAL["ink2"], label="B7..4", label_dx=22, label_dy=-4))

    # Tie-off cascading inputs on LSB Chip #1
    tie_ys = [(202, "I> = 0", PAL["muted"]), (255, "I= = 1", PAL["moss"]), (308, "I< = 0", PAL["muted"])]
    for ty, tlbl, tcol in tie_ys:
        b.append(_txt(512, ty + 4, tlbl, size=10.5, color=tcol, bold=True, mono=True, anchor="end"))
        b.append(_wire([(514, ty), (522, ty)], color=tcol, width=2))

    # Cascade wires Chip #1 -> Chip #2
    for ty, lbl, col in [(202, "A>B", PAL["moss"]), (255, "A=B", PAL["ochre"]), (308, "A<B", PAL["clay"])]:
        b.append(arrow(668, ty, 728, ty, color=col, label=lbl, label_dy=-7))
        b.append(arrow(876, ty, 914, ty, color=col))
    b.append(_txt(896, 190, ">", size=12, color=PAL["moss"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(896, 243, "=", size=12, color=PAL["ochre"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(896, 296, "<", size=12, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # Bottom Cascade Rule Box
    b.append(rect_box(474, 368, 432, 132, fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], rx=10))
    b.append(_txt(490, 392, "IC 7485 Cascading Rules (Pin-to-Pin Expansion):", size=11.5, color=PAL["ochre"], bold=True))
    b.append(_txt(490, 416, "• LSB Stage (#1): Tie  I(A=B) = HIGH (1),  I(A>B) = I(A<B) = LOW (0).", size=10.8, color=PAL["ink"], mono=True))
    b.append(_txt(490, 438, "• Connect Stage #1 outputs directly into Stage #2 cascade inputs.", size=10.8, color=PAL["ink2"]))
    b.append(_txt(490, 458, "• Stage #2 (MSB) outputs give the final 8-bit comparison result.", size=10.8, color=PAL["ink2"]))
    b.append(_txt(490, 482, "• Chain 4× IC 7485 chips for a full 16-bit magnitude comparator.", size=10.8, color=PAL["moss"], bold=True))

    svg = wrap_svg("ELC-3.9", "Magnitude Comparator & IC 7485 Cascading", "1-bit / 2-bit comparator logic (A>B, A=B, A<B) and 4-bit IC 7485 cascading expansion to 8 bits", "\n  ".join(b))
    return _meta(
        "elec-comparator-7485", "sub-elec", "sub-elec-u3", "ELC-3.9",
        "Magnitude Comparator & IC 7485 Cascading",
        "1-bit and 2-bit magnitude comparator gate logic (A>B, A=B, A<B) alongside two cascaded 4-bit IC 7485 comparators configured for 8-bit word comparison.",
        ["comparator", "magnitude-comparator", "ic-7485", "cascading", "xnor"],
        svg,
    )


# ============================================================================
# WEB DESIGNING (12 DIAGRAMS)
# ============================================================================

def _d19_html5_semantic_layout():
    b = []
    # Left Browser Wireframe: Semantic HTML5 (x=36..576)
    b.append(_card(36, 98, 540, 420, "Semantic HTML5 Page Architecture (Meaningful Landmarks)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    # Browser chrome dots
    for dx, dc in [(54, PAL["brick"]), (70, PAL["ochre"]), (86, PAL["moss"])]:
        b.append(f'<circle cx="{dx}" cy="144" r="4.5" fill="{dc}"/>')
    b.append(rect_box(106, 134, 452, 20, "https://bca.edu/index.html", fill=PAL["bg"], stroke=PAL["border"], title_color=PAL["muted"], rx=6, title_size=10.5, mono=True))

    # <header>
    b.append(rect_box(54, 164, 504, 44, "<header>  Site Banner & Logo", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=8, title_size=12.5, mono=True))
    # <nav>
    b.append(rect_box(54, 214, 504, 34, "<nav>   Home  •  Units  •  Labs  •  Contact", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=8, title_size=11.5, mono=True))
    # <main> wrapper
    b.append(f'<rect x="54" y="256" width="346" height="198" rx="10" fill="{PAL["bg"]}" stroke="{PAL["ink2"]}" stroke-width="1.6" stroke-dasharray="5,3"/>')
    b.append(_txt(68, 276, "<main>  Primary Content Area", size=11.5, color=PAL["ink"], bold=True, mono=True))
    b.append(rect_box(68, 286, 318, 72, "<section>  Thematic Group", "e.g., Unit 1 HTML5 Overview", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=8, title_size=12, mono=True))
    b.append(rect_box(68, 368, 318, 74, "<article>  Self-Contained Post", "Blog entry, news card, or lab tutorial", fill=PAL["card"], stroke=PAL["moss"], title_color=PAL["moss"], rx=8, title_size=12, mono=True))
    # <aside>
    b.append(rect_box(410, 256, 148, 198, "<aside>\n\nSidebar\nQuick Links\n& Notes", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=10, title_size=12, mono=True))
    # <footer>
    b.append(rect_box(54, 462, 504, 40, "<footer>  © 2026 FY BCA • Sitemap & Credits", fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["ink2"], rx=8, title_size=11.5, mono=True))

    # Right Panel: Legacy <div> Soup vs Semantic Benefits (x=592..924)
    b.append(_card(592, 98, 332, 214, "Legacy Pre-HTML5 '<div> Soup'", hdr_fill=PAL["brick_bg"], hdr_color=PAL["brick"]))
    b.append(rect_box(610, 140, 296, 156, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_code_lines(624, 162, [
        ('<div id="header">...</div>', PAL["brick"]),
        ('<div class="nav">...</div>', PAL["brick"]),
        ('<div id="content">', PAL["muted"]),
        ('  <div class="box">...</div>', PAL["muted"]),
        ('  <div class="side">...</div>', PAL["muted"]),
        ('</div>', PAL["muted"]),
        ('<div id="footer">...</div>', PAL["brick"]),
    ], line_h=19, size=11.2))
    b.append(_pill(794, 148, 102, 22, "No Meaning!", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=10))

    b.append(_card(592, 324, 332, 194, "Why Semantic HTML5 Wins", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))
    benefits_clean = [
        ("SEO Boost", "Crawlers prioritize <main>.", PAL["moss"]),
        ("A11y Ready", "Screen readers map landmarks.", PAL["slate"]),
        ("Readable", "Clear structure, zero div soup.", PAL["clay"]),
    ]
    for i, (bt, bd, bc) in enumerate(benefits_clean):
        by = 368 + i * 48
        b.append(_pill(608, by, 100, 26, bt, fill=PAL["bg"], stroke=bc, color=bc, mono=False, size=11))
        b.append(_txt(718, by + 17, bd, size=11, color=PAL["ink2"]))

    svg = wrap_svg("WEB-1.1", "HTML5 Semantic Page Layout", "Wireframe of <header>, <nav>, <main>, <section>, <article>, <aside>, <footer> vs legacy <div> soup", "\n  ".join(b))
    return _meta(
        "web-html5-semantic-layout", "sub-web", "sub-web-u1", "WEB-1.1",
        "HTML5 Semantic Layout vs Legacy <div> Soup",
        "Visual comparison of HTML5 semantic landmark elements (<header>, <nav>, <main>, <section>, <article>, <aside>, <footer>) against legacy non-semantic <div> soup.",
        ["html5", "semantic-html", "layout", "accessibility", "seo"],
        svg,
    )


def _d20_html_table_anatomy():
    b = []
    # Left Card: Visual Table Anatomy (x=36..584)
    b.append(_card(36, 98, 548, 420, "HTML Table Grid Anatomy (Spacing, Padding & Spans)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))

    # Outer table border showing cellspacing gap
    tx, ty = 78, 152
    b.append(f'<rect x="{tx}" y="{ty}" width="466" height="274" rx="8" fill="{PAL["ochre_bg"]}" stroke="{PAL["ink"]}" stroke-width="2.2"/>')
    b.append(_txt(tx + 8, ty - 8, "<table> outer border   •   ochre gap = cellspacing", size=10.8, color=PAL["ochre"], bold=True))

    # Row 0: <thead> with colspan="2"
    # Cell (0,0) Subject
    b.append(rect_box(tx + 12, ty + 12, 134, 48, "Subject", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=5, title_size=12.5))
    # Cell (0,1..2) colspan="2"
    b.append(rect_box(tx + 158, ty + 12, 296, 48, 'Marks   (colspan="2")', fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=5, title_size=12.5, mono=True))

    # Row 1 & Row 2: <tbody> with rowspan="2" on first col
    # Cell (1..2, 0) rowspan="2"
    b.append(rect_box(tx + 12, ty + 72, 134, 132, 'BCA Sem I\n(rowspan="2")', fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=5, title_size=11.5, mono=True))
    # Cell (1,1) showing visible cellpadding cushion!
    b.append(f'<rect x="{tx+158}" y="{ty+72}" width="142" height="60" rx="5" fill="{PAL["moss_bg"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    b.append(f'<rect x="{tx+170}" y="{ty+84}" width="118" height="36" rx="3" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.2" stroke-dasharray="4,2"/>')
    b.append(_txt(tx + 229, ty + 106, "Theory: 70", size=11.5, color=PAL["ink"], bold=True, mono=True, anchor="middle"))
    # Cell (1,2)
    b.append(rect_box(tx + 312, ty + 72, 142, 60, "Practical: 30", fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["ink"], rx=5, title_size=12, mono=True))
    # Cell (2,1) & (2,2)
    b.append(rect_box(tx + 158, ty + 144, 142, 60, "Internal: 25", fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["ink"], rx=5, title_size=12, mono=True))
    b.append(rect_box(tx + 312, ty + 144, 142, 60, "Viva: 25", fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["ink"], rx=5, title_size=12, mono=True))

    # Row 3: <tfoot>
    b.append(rect_box(tx + 12, ty + 216, 442, 46, '<tfoot>  Total Credit Score: 150   (colspan="3")', fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["ink2"], rx=5, title_size=11.5, mono=True))

    # Side section brackets (thead / tbody / tfoot)
    b.append(_txt(tx - 10, ty + 40, "thead", size=10, color=PAL["moss"], bold=True, mono=True, anchor="end"))
    b.append(_txt(tx - 10, ty + 142, "tbody", size=10, color=PAL["slate"], bold=True, mono=True, anchor="end"))
    b.append(_txt(tx - 10, ty + 244, "tfoot", size=10, color=PAL["muted"], bold=True, mono=True, anchor="end"))

    # Legend pills below table
    b.append(_pill(56, 444, 240, 28, "Green Cushion = cellpadding", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))
    b.append(_pill(310, 444, 254, 28, "Ochre Gap = cellspacing", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], size=11))
    b.append(_txt(310, 496, "CSS equivalents: padding (on td/th) & border-spacing (on table)", size=10.8, color=PAL["muted"], anchor="middle"))

    # Right Card: Exact HTML Markup (x=600..924)
    b.append(_card(600, 98, 324, 420, "Exact HTML5 Table Markup", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(rect_box(616, 140, 292, 266, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_code_lines(628, 162, [
        ('<table cellspacing="10"', PAL["slate"]),
        ('       cellpadding="12">', PAL["slate"]),
        ('  <thead>', PAL["moss"]),
        ('    <tr>', PAL["ink2"]),
        ('      <th>Subject</th>', PAL["ink"]),
        ('      <th colspan="2">Marks</th>', PAL["clay"]),
        ('    </tr>', PAL["ink2"]),
        ('  </thead>', PAL["moss"]),
        ('  <tbody>', PAL["slate"]),
        ('    <tr>', PAL["ink2"]),
        ('      <td rowspan="2">BCA</td>', PAL["slate"]),
        ('      <td>Theory: 70</td>', PAL["ink"]),
        ('      <td>Practical: 30</td>', PAL["ink"]),
        ('    </tr>', PAL["ink2"]),
        ('  </tbody>', PAL["slate"]),
        ('</table>', PAL["slate"]),
    ], line_h=15.5, size=10.8))

    b.append(rect_box(616, 420, 292, 82, fill=PAL["clay_bg"], stroke=PAL["clay_bd"], rx=9))
    b.append(_txt(630, 442, "Span Memory Hook:", size=11.5, color=PAL["clay"], bold=True))
    b.append(_txt(630, 464, '• colspan="n" → merges → horizontally', size=10.8, color=PAL["ink"], mono=True))
    b.append(_txt(630, 484, '• rowspan="n" → merges ↓ vertically', size=10.8, color=PAL["ink"], mono=True))

    svg = wrap_svg("WEB-1.2", "HTML Table Anatomy & Cell Spanning", "Visual breakdown of <thead>, <tbody>, <tfoot>, colspan, rowspan, cellpadding, and cellspacing", "\n  ".join(b))
    return _meta(
        "web-html-table-anatomy", "sub-web", "sub-web-u1", "WEB-1.2",
        "HTML Table Anatomy (colspan, rowspan, Spacing)",
        "Structural blueprint of an HTML table illustrating <thead>, <tbody>, <tfoot>, colspan='2', rowspan='2', inner cellpadding, and outer cellspacing.",
        ["html-tables", "colspan", "rowspan", "cellpadding", "cellspacing"],
        svg,
    )


def _d21_iframe_nesting():
    b = []
    # Left Browser Window: Parent Document with Embedded Iframe (x=36..610)
    b.append(_card(36, 98, 574, 420, "Parent Document: index.html  (Top-Level Browsing Context)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    # Address bar
    b.append(rect_box(54, 140, 538, 26, "https://bca-portal.edu/index.html", fill=PAL["bg"], stroke=PAL["border"], title_color=PAL["muted"], rx=7, title_size=11, mono=True))

    # Left Sidebar inside parent (<nav> with target="frameA" links)
    b.append(rect_box(54, 178, 178, 322, fill=PAL["rail"], stroke=PAL["border_strong"], rx=10))
    b.append(_txt(68, 202, "Parent <nav>", size=12, color=PAL["ink"], bold=True, mono=True))
    b.append(rect_box(66, 218, 154, 46, "Unit 1 Notes", 'target="frameA"', fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=7, title_size=11.5))
    b.append(rect_box(66, 276, 154, 46, "Unit 2 Forms", 'target="frameA"', fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=7, title_size=11.5))
    b.append(rect_box(66, 334, 154, 46, "External Docs", 'target="_blank"', fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["ink2"], rx=7, title_size=11.5))
    b.append(_txt(143, 412, "Clicking a link loads", size=10.5, color=PAL["muted"], anchor="middle"))
    b.append(_txt(143, 428, "URL inside matching", size=10.5, color=PAL["muted"], anchor="middle"))
    b.append(_txt(143, 444, 'name="frameA"!', size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # Embedded <iframe> on right inside parent
    b.append(f'<rect x="256" y="178" width="336" height="322" rx="10" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2.2" stroke-dasharray="6,3"/>')
    b.append(rect_box(266, 188, 316, 32, '<iframe name="frameA" src="unit2.html">', fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=6, title_size=10.8, mono=True))
    # Nested document inside iframe
    b.append(rect_box(274, 232, 300, 254, fill=PAL["bg"], stroke=PAL["border"], rx=8))
    b.append(_pill(288, 246, 154, 24, "Nested DOM: unit2.html", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=10.5))
    b.append(_txt(288, 294, "Unit 2: HTML5 Forms", size=14, color=PAL["ink"], bold=True))
    b.append(_txt(288, 316, "• Independent window & document", size=11, color=PAL["ink2"]))
    b.append(_txt(288, 336, "• Own CSS & JS scope (isolated)", size=11, color=PAL["ink2"]))
    b.append(_txt(288, 356, "• Parent page stays mounted!", size=11, color=PAL["ink2"]))
    b.append(rect_box(288, 378, 272, 92, fill=PAL["card"], stroke=PAL["border"], rx=7))
    b.append(_txt(302, 400, "Nested Content Preview", size=11, color=PAL["slate"], bold=True))
    b.append(f'<rect x="302" y="412" width="210" height="10" rx="4" fill="{PAL["rail"]}"/>')
    b.append(f'<rect x="302" y="430" width="170" height="10" rx="4" fill="{PAL["rail"]}"/>')
    b.append(f'<rect x="302" y="448" width="120" height="10" rx="4" fill="{PAL["moss_bg"]}"/>')

    # Curved/straight navigation arrow from clicked link to iframe
    b.append(arrow(220, 299, 264, 299, color=PAL["clay"], marker="arr-clay", width=2.4))

    # Right Panel: Syntax & Target Reference (x=626..924)
    b.append(_card(626, 98, 298, 206, "Link → Iframe Pairing Code", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(rect_box(640, 140, 270, 148, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_code_lines(650, 162, [
        ('<a href="unit2.html"', PAL["moss"]),
        ('   target="frameA">', PAL["clay"]),
        ('  Unit 2 Forms', PAL["ink"]),
        ('</a>', PAL["moss"]),
        ('', PAL["ink"]),
        ('<iframe src="unit1.html"', PAL["slate"]),
        ('  name="frameA"', PAL["clay"]),
        ('  width="600" height="400">', PAL["slate"]),
        ('</iframe>', PAL["slate"]),
    ], line_h=15.2, size=10.5))

    b.append(table_svg(
        626, 318, [96, 202],
        ["target Value", "Destination Context"],
        [
            ['"frameA"', "Named <iframe> window"],
            ['"_self"', "Current frame (default)"],
            ['"_blank"', "Opens a brand-new tab"],
            ['"_parent"', "Immediate parent frame"],
            ['"_top"', "Full top browser window"],
        ],
        row_h=33,
        header_fill=PAL["ochre_bg"],
    ))

    svg = wrap_svg("WEB-1.3", "Nested <iframe> & Target Navigation Flow", "Parent document embedding <iframe name='frameA'> driven by <a target='frameA'> hyperlinks", "\n  ".join(b))
    return _meta(
        "web-iframe-nesting", "sub-web", "sub-web-u1", "WEB-1.3",
        "HTML <iframe> Nesting & Link Targeting",
        "Architecture of a parent HTML document hosting an embedded <iframe name='frameA'> navigated via <a target='frameA'> links, plus target attribute reference.",
        ["iframe", "target-attribute", "html5", "nested-browsing-context"],
        svg,
    )


def _d22_html5_forms_controls():
    b = []
    # Left/Center Mock Browser Form UI (x=36..610)
    b.append(_card(36, 98, 574, 420, "HTML5 Form Controls Wireframe  (<form method='POST'>)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Row 1: text & email
    b.append(_txt(54, 152, 'Full Name  (type="text" required)', size=10.8, color=PAL["ink2"], bold=True))
    b.append(rect_box(54, 160, 260, 32, fill=PAL["card"], stroke=PAL["moss"], rx=7))
    b.append(_txt(66, 180, "Aarav Kulkarni", size=11.5, color=PAL["ink"], mono=True))

    b.append(_txt(332, 152, 'Email  (type="email" placeholder)', size=10.8, color=PAL["ink2"], bold=True))
    b.append(rect_box(332, 160, 260, 32, fill=PAL["card"], stroke=PAL["slate"], rx=7))
    b.append(_txt(344, 180, "aarav@bca.edu", size=11.5, color=PAL["muted"], mono=True))

    # Row 2: date & range
    b.append(_txt(54, 216, 'DOB  (type="date" min="2000-01-01")', size=10.8, color=PAL["ink2"], bold=True))
    b.append(rect_box(54, 224, 260, 32, fill=PAL["card"], stroke=PAL["border_strong"], rx=7))
    b.append(_txt(66, 244, "2007-08-14", size=11.5, color=PAL["ink"], mono=True))
    b.append(_pill(274, 230, 32, 20, "CAL", fill=PAL["rail"], stroke=PAL["border"], color=PAL["ink2"], size=9))

    b.append(_txt(332, 216, 'Lab Skill  (type="range" min="0" max="100")', size=10.8, color=PAL["ink2"], bold=True))
    b.append(f'<rect x="336" y="238" width="248" height="6" rx="3" fill="{PAL["rail"]}" stroke="{PAL["border"]}"/>')
    b.append(f'<rect x="336" y="238" width="176" height="6" rx="3" fill="{PAL["moss"]}"/>')
    b.append(f'<circle cx="512" cy="241" r="8" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="2.5"/>')
    b.append(_txt(512, 264, "72%", size=10, color=PAL["moss"], bold=True, mono=True, anchor="middle"))

    # Row 3: radio & checkbox
    b.append(_txt(54, 286, 'Semester  (type="radio" name="sem")', size=10.8, color=PAL["ink2"], bold=True))
    b.append(f'<circle cx="68" cy="308" r="7" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="2"/>')
    b.append(f'<circle cx="68" cy="308" r="3.5" fill="{PAL["moss"]}"/>')
    b.append(_txt(82, 312, "Sem I", size=11.5, color=PAL["ink"]))
    b.append(f'<circle cx="154" cy="308" r="7" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="2"/>')
    b.append(_txt(168, 312, "Sem II", size=11.5, color=PAL["muted"]))

    b.append(_txt(332, 286, 'Electives  (type="checkbox")', size=10.8, color=PAL["ink2"], bold=True))
    b.append(f'<rect x="334" y="300" width="15" height="15" rx="3" fill="{PAL["moss"]}" stroke="{PAL["moss"]}"/>')
    b.append(_txt(341.5, 312, "✓", size=11, color="#FFFFFF", bold=True, anchor="middle"))
    b.append(_txt(356, 312, "HTML/CSS", size=11.5, color=PAL["ink"]))
    b.append(f'<rect x="444" y="300" width="15" height="15" rx="3" fill="{PAL["moss"]}" stroke="{PAL["moss"]}"/>')
    b.append(_txt(451.5, 312, "✓", size=11, color="#FFFFFF", bold=True, anchor="middle"))
    b.append(_txt(466, 312, "jQuery", size=11.5, color=PAL["ink"]))

    # Row 4: <select> dropdown
    b.append(_txt(54, 352, 'Track  (<select><option>...</option></select>)', size=10.8, color=PAL["ink2"], bold=True))
    b.append(rect_box(54, 360, 538, 34, fill=PAL["card"], stroke=PAL["border_strong"], rx=7))
    b.append(_txt(68, 381, "FY BCA (Science) — Web Designing & Electronics", size=11.5, color=PAL["ink"]))
    b.append(_txt(574, 381, "▼", size=11, color=PAL["muted"], anchor="end"))

    # Row 5: Submit & Reset buttons
    b.append(rect_box(54, 418, 176, 38, 'type="submit"', fill=PAL["moss"], stroke=PAL["moss"], title_color="#FFFFFF", rx=9, title_size=12, mono=True))
    b.append(rect_box(246, 418, 154, 38, 'type="reset"', fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["ink2"], rx=9, title_size=12, mono=True))
    b.append(_pill(420, 424, 172, 26, "Native Validation ✓", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=10.8))

    b.append(_txt(323, 494, "Always bind <label for='id'> to <input id='id'> for keyboard & screen-reader focus.", size=10.8, color=PAL["muted"], anchor="middle"))

    # Right Panel: HTML5 Validation Attributes Reference (x=626..924)
    b.append(_card(626, 98, 298, 420, "HTML5 Validation Attributes", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))
    attrs = [
        ("required", "Blocks submit if field is empty", PAL["clay"]),
        ('pattern="[A-Z]{3}"', "Regex match on input text", PAL["slate"]),
        ("min / max / step", "Bounds for number, date, range", PAL["moss"]),
        ("maxlength", "Caps character input count", PAL["ochre"]),
        ("placeholder", "Hint text shown when empty", PAL["ink2"]),
        ("readonly / disabled", "Lock edits (disabled not sent)", PAL["brick"]),
    ]
    for i, (at, ad, ac) in enumerate(attrs):
        ay = 142 + i * 58
        b.append(rect_box(642, ay, 266, 48, fill=PAL["bg"], stroke=PAL["border"], rx=8))
        b.append(_txt(654, ay + 20, at, size=11.5, color=ac, bold=True, mono=True))
        b.append(_txt(654, ay + 38, ad, size=10.8, color=PAL["ink2"]))

    svg = wrap_svg("WEB-2.1", "HTML5 Form Controls & Validation", "Visual wireframe of text, email, date, range, radio, checkbox, select, and submit controls", "\n  ".join(b))
    return _meta(
        "web-html5-forms-controls", "sub-web", "sub-web-u2", "WEB-2.1",
        "HTML5 Form Controls & Validation Attributes",
        "Interactive-style wireframe of core HTML5 form inputs (text, email, date, range, radio, checkbox, select, submit) paired with native browser validation attributes.",
        ["html5-forms", "input-types", "validation", "accessibility"],
        svg,
    )


def _d23_http_get_vs_post():
    b = []
    # Top Card: HTTP GET Flow (y=98..236)
    b.append(_card(36, 98, 888, 138, "HTTP GET — Parameters Appended to URL Query String", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(rect_box(54, 146, 124, 72, "Browser", "Visible URL Bar", fill=PAL["bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=10, title_size=13))
    b.append(arrow(178, 182, 232, 182, color=PAL["moss"], marker="arr-moss", width=2.3))

    # GET HTTP Packet
    b.append(rect_box(236, 140, 486, 84, fill=PAL["card"], stroke=PAL["moss"], rx=9))
    b.append(_txt(250, 162, "GET /search?q=bca&sem=1 HTTP/1.1", size=12, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(250, 182, "Host: portal.bca.edu   |   Accept: text/html", size=11, color=PAL["ink2"], mono=True))
    b.append(_pill(250, 192, 126, 22, "Body: (Empty)", fill=PAL["rail"], stroke=PAL["border"], color=PAL["muted"], size=10))
    b.append(_pill(386, 192, 108, 22, "Bookmarkable", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=10))
    b.append(_pill(504, 192, 98, 22, "Idempotent", fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], color=PAL["ochre"], size=10))
    b.append(_pill(612, 192, 98, 22, "Cacheable", fill=PAL["slate_bg"], stroke=PAL["slate_bd"], color=PAL["slate"], size=10))

    b.append(arrow(722, 182, 778, 182, color=PAL["moss"], marker="arr-moss", width=2.3))
    b.append(rect_box(782, 146, 124, 72, "Web Server", "Returns 200 OK", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=10, title_size=12.5))

    # Middle Card: HTTP POST Flow (y=248..388)
    b.append(_card(36, 248, 888, 140, "HTTP POST — Payload Sent Inside HTTP Request Body", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    b.append(rect_box(54, 298, 124, 72, "Browser", "Clean URL Bar", fill=PAL["bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=10, title_size=13))
    b.append(arrow(178, 334, 232, 334, color=PAL["clay"], marker="arr-clay", width=2.3))

    # POST HTTP Packet
    b.append(rect_box(236, 290, 486, 86, fill=PAL["card"], stroke=PAL["clay"], rx=9))
    b.append(_txt(250, 312, "POST /login HTTP/1.1", size=12, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(250, 330, "Content-Type: application/x-www-form-urlencoded", size=10.8, color=PAL["ink2"], mono=True))
    b.append(_pill(250, 342, 234, 24, "Body: user=arjun&pass=••••••", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=10.8))
    b.append(_pill(494, 342, 108, 24, "Hidden URL", fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], color=PAL["ochre"], size=10))
    b.append(_pill(610, 342, 100, 24, "Files / Big", fill=PAL["slate_bg"], stroke=PAL["slate_bd"], color=PAL["slate"], size=10))

    b.append(arrow(722, 334, 778, 334, color=PAL["clay"], marker="arr-clay", width=2.3))
    b.append(rect_box(782, 298, 124, 72, "Web Server", "Updates State", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=10, title_size=12.5))

    # Bottom Comparison Table (y=402..520)
    b.append(table_svg(
        36, 402, [168, 360, 360],
        ["Criteria", "HTTP GET", "HTTP POST"],
        [
            ["Data Location", "URL Query String (?key=val) — visible in logs", "HTTP Request Body — hidden from URL/history"],
            ["Payload & Binary", "ASCII only, limited length (~2–8 KB)", "Unlimited size, supports binary file uploads"],
            ["Safety / Use Case", "Read-only, idempotent (Search, Filters)", "Creates/mutates server data (Login, Checkout)"],
        ],
        row_h=29,
        header_fill=PAL["slate_bg"],
    ))

    svg = wrap_svg("WEB-2.2", "HTTP GET vs POST Request Anatomy", "Browser-to-Server packet comparison contrasting URL query parameters (GET) vs request body payloads (POST)", "\n  ".join(b))
    return _meta(
        "web-http-get-vs-post", "sub-web", "sub-web-u2", "WEB-2.2",
        "HTTP GET vs POST Packet Comparison",
        "Side-by-side HTTP packet inspection of GET /search?q=bca (URL query string, idempotent) versus POST /login (request body payload, state-changing) with comparison matrix.",
        ["http", "get-vs-post", "forms", "request-packet", "web-protocol"],
        svg,
    )


def _d24_css_box_model():
    b = []
    # Left Card: Concentric Box Model (x=36..568)
    b.append(_card(36, 98, 532, 420, "Concentric CSS Box Model Layers", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Layer 1: Margin (outer dashed)
    b.append(f'<rect x="64" y="144" width="476" height="316" rx="14" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="2" stroke-dasharray="7,4"/>')
    b.append(_txt(302, 168, "MARGIN  (20px)  —  Transparent outer spacing", size=11.5, color=PAL["ochre"], bold=True, mono=True, anchor="middle"))

    # Layer 2: Border (thick solid frame)
    b.append(f'<rect x="108" y="184" width="388" height="236" rx="11" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="4.5"/>')
    b.append(_txt(302, 208, "BORDER  (4px solid)", size=11.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # Layer 3: Padding
    b.append(f'<rect x="150" y="222" width="304" height="160" rx="9" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.8" stroke-dasharray="4,3"/>')
    b.append(_txt(302, 246, "PADDING  (16px)  —  Inner cushion", size=11.5, color=PAL["moss"], bold=True, mono=True, anchor="middle"))

    # Layer 4: Content
    b.append(rect_box(196, 264, 212, 78, "CONTENT\n240px × 90px", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=7, title_size=13.5, mono=True))

    # Side numeric labels for symmetry
    b.append(_txt(86, 306, "20", size=11, color=PAL["ochre"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(518, 306, "20", size=11, color=PAL["ochre"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(129, 306, "4", size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(475, 306, "4", size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(173, 306, "16", size=11, color=PAL["moss"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(431, 306, "16", size=11, color=PAL["moss"], bold=True, mono=True, anchor="middle"))

    b.append(_txt(302, 492, "Background color/image fills Content + Padding (never Margin).", size=11, color=PAL["muted"], anchor="middle"))

    # Right Panel: content-box vs border-box width math (x=584..924)
    b.append(_card(584, 98, 340, 202, "box-sizing: content-box (Default)", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    b.append(_txt(600, 150, "CSS:  width: 240px; padding: 16px; border: 4px;", size=10.5, color=PAL["ink2"], mono=True))
    # Visual bar showing expansion to 280px
    b.append(rect_box(600, 166, 308, 38, "240 + 32 (pad) + 8 (bdr) = 280px", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=7, title_size=11.5, mono=True))
    b.append(_txt(600, 228, "• Declared width applies ONLY to Content.", size=11, color=PAL["ink2"]))
    b.append(_txt(600, 248, "• Padding & border ADD extra outer width.", size=11, color=PAL["ink2"]))
    b.append(_pill(600, 262, 308, 26, "Rendered Box Width = 280px (Overflows!)", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11))

    b.append(_card(584, 314, 340, 204, "box-sizing: border-box (Modern Best)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(_txt(600, 366, "CSS:  * { box-sizing: border-box; }", size=11, color=PAL["moss"], bold=True, mono=True))
    b.append(rect_box(600, 382, 264, 38, "200 (content) + 32 + 8 = 240px", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=7, title_size=11.5, mono=True))
    b.append(_txt(600, 444, "• Declared 240px INCLUDES padding & border.", size=11, color=PAL["ink2"]))
    b.append(_txt(600, 464, "• Content auto-shrinks to 200px to stay exact.", size=11, color=PAL["ink2"]))
    b.append(_pill(600, 478, 308, 26, "Rendered Box Width = 240px (Predictable ✓)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))

    svg = wrap_svg("WEB-3.1", "CSS Box Model & box-sizing Math", "Concentric Margin → Border → Padding → Content layers with content-box vs border-box width calculation", "\n  ".join(b))
    return _meta(
        "web-css-box-model", "sub-web", "sub-web-u3", "WEB-3.1",
        "CSS Box Model & box-sizing Comparison",
        "Classic concentric CSS Box Model (Margin, Border, Padding, Content) with side-by-side rendered width calculations for content-box (280px) versus border-box (240px).",
        ["css-box-model", "margin", "padding", "border-box", "content-box"],
        svg,
    )


def _d25_css_specificity():
    b = []
    # Left Card: Specificity Hierarchy Pyramid (x=36..514)
    b.append(_card(36, 98, 478, 420, "CSS Specificity Priority Pyramid (a, b, c, d)", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))

    # Override Crown Note
    b.append(_pill(138, 140, 274, 26, "!important  (Nuclear Override — Avoid)", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11))

    # 4 Pyramid Tiers (trapezoids widening downwards)
    tiers = [
        (178, "222,178 328,178 360,240 190,240", PAL["brick_bg"], PAL["brick"], "Inline", "1000", "(1,0,0,0)"),
        (246, "186,246 364,246 398,312 152,312", PAL["clay_bg"], PAL["clay"], "#id Selector", "100", "(0,1,0,0)"),
        (318, "148,318 402,318 438,386 112,386", PAL["ochre_bg"], PAL["ochre"], ".class, [attr], :hover", "10", "(0,0,1,0)"),
        (392, "108,392 442,392 480,462 70,462", PAL["moss_bg"], PAL["moss"], "element (div, p), ::before", "1", "(0,0,0,1)"),
    ]
    for ty, pts, fl, col, lbl, wt, tup in tiers:
        b.append(f'<polygon points="{pts}" fill="{fl}" stroke="{col}" stroke-width="2"/>')
        b.append(_txt(275, ty + 28, lbl, size=12.5, color=col, bold=True, mono=True, anchor="middle"))
        b.append(_txt(275, ty + 48, f"Weight {wt}   •   {tup}", size=11, color=PAL["ink2"], mono=True, anchor="middle"))

    b.append(_txt(275, 496, "Universal (*) & combinators (>, +, ~) add ZERO (0,0,0,0) specificity.", size=10.8, color=PAL["muted"], anchor="middle"))

    # Right Card: Concrete Selector Showdown (x=530..924)
    b.append(_card(530, 98, 394, 420, "Specificity Score Showdown", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    b.append(table_svg(
        546, 144, [186, 86, 90],
        ["CSS Selector", "Tuple", "Rank"],
        [
            ['style="color:red"', "(1,0,0,0)", "#1 Winner"],
            ["#nav .btn:hover", "(0,1,2,0)", "#2"],
            ["#header a", "(0,1,0,1)", "#3"],
            ["ul.menu li.active", "(0,0,2,2)", "#4"],
            [".card p", "(0,0,1,1)", "#5"],
            ["div p", "(0,0,0,2)", "#6"],
            ["*", "(0,0,0,0)", "Lowest"],
        ],
        row_h=30,
        header_fill=PAL["slate_bg"],
    ))

    # Key Cascade Tie-Breaker Box
    b.append(rect_box(546, 400, 362, 102, fill=PAL["bg"], stroke=PAL["border"], rx=10))
    b.append(_txt(560, 422, "Golden Cascade Rules:", size=11.5, color=PAL["moss"], bold=True))
    b.append(_txt(560, 444, "1. Compare left-to-right: 1 #id beats 100 .classes!", size=10.8, color=PAL["clay"], bold=True))
    b.append(_txt(560, 464, "2. Equal specificity → Last rule in CSS file wins.", size=10.8, color=PAL["ink2"]))
    b.append(_txt(560, 484, "3. Inline styles override external & internal CSS.", size=10.8, color=PAL["ink2"]))

    svg = wrap_svg("WEB-3.2", "CSS Specificity Priority Pyramid", "Selector weight hierarchy from Inline (1000) down to Element (1) with concrete showdown rankings", "\n  ".join(b))
    return _meta(
        "web-css-specificity", "sub-web", "sub-web-u3", "WEB-3.2",
        "CSS Specificity Hierarchy & Showdown",
        "Four-tier CSS specificity pyramid (Inline 1000 > #id 100 > .class/:hover 10 > element 1) with worked tuple comparisons and cascade tie-breaker rules.",
        ["css-specificity", "cascade", "selectors", "css3"],
        svg,
    )


def _d26_css_positioning():
    b = []
    # 2x3 Grid of 5 positioning modes + 1 summary card
    cw, ch, gap = 286, 202, 15
    # Card 1: static
    x, y = 36, 98
    b.append(_card(x, y, cw, ch, "1. position: static  (Default)", hdr_fill=PAL["rail"], hdr_color=PAL["ink"]))
    b.append(rect_box(x + 18, y + 42, 250, 102, fill=PAL["bg"], stroke=PAL["border"], rx=8))
    b.append(rect_box(x + 30, y + 54, 68, 34, "Box 1", fill=PAL["card"], stroke=PAL["border_strong"], rx=6, title_size=11))
    b.append(rect_box(x + 108, y + 54, 68, 34, "Box 2", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=6, title_size=11))
    b.append(rect_box(x + 186, y + 54, 68, 34, "Box 3", fill=PAL["card"], stroke=PAL["border_strong"], rx=6, title_size=11))
    b.append(_txt(x + 143, y + 124, "Normal document flow only.", size=10.8, color=PAL["muted"], anchor="middle"))
    b.append(_txt(x + 143, y + 172, "top / left / z-index have NO effect.", size=11, color=PAL["ink2"], bold=True, anchor="middle"))

    # Card 2: relative
    x, y = 36 + cw + gap, 98
    b.append(_card(x, y, cw, ch, "2. position: relative", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(rect_box(x + 18, y + 42, 250, 102, fill=PAL["bg"], stroke=PAL["border"], rx=8))
    b.append(rect_box(x + 30, y + 54, 64, 34, "Box 1", fill=PAL["card"], stroke=PAL["border_strong"], rx=6, title_size=11))
    # Ghost original slot
    b.append(f'<rect x="{x+104}" y="{y+54}" width="64" height="34" rx="6" fill="none" stroke="{PAL["muted"]}" stroke-width="1.4" stroke-dasharray="4,3"/>')
    b.append(rect_box(x + 178, y + 54, 64, 34, "Box 3", fill=PAL["card"], stroke=PAL["border_strong"], rx=6, title_size=11))
    # Shifted Box 2
    b.append(rect_box(x + 126, y + 88, 64, 34, "Box 2", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=6, title_size=11))
    b.append(arrow(x + 136, y + 72, x + 150, y + 86, color=PAL["moss"], marker="arr-moss"))
    b.append(_txt(x + 143, y + 164, "Offsets from ITS OWN ghost slot.", size=11, color=PAL["moss"], bold=True, anchor="middle"))
    b.append(_txt(x + 143, y + 184, "Original space stays reserved in flow.", size=10.5, color=PAL["muted"], anchor="middle"))

    # Card 3: absolute
    x, y = 36 + 2 * (cw + gap), 98
    b.append(_card(x, y, cw, ch, "3. position: absolute", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))
    b.append(f'<rect x="{x+18}" y="{y+42}" width="250" height="102" rx="8" fill="{PAL["bg"]}" stroke="{PAL["clay"]}" stroke-width="1.6" stroke-dasharray="5,3"/>')
    b.append(_txt(x + 28, y + 58, "Nearest positioned parent (relative)", size=9.8, color=PAL["clay"], bold=True))
    b.append(rect_box(x + 30, y + 72, 68, 34, "Box 1", fill=PAL["card"], stroke=PAL["border_strong"], rx=6, title_size=11))
    b.append(rect_box(x + 108, y + 72, 68, 34, "Box 3", fill=PAL["card"], stroke=PAL["border_strong"], rx=6, title_size=11))
    b.append(rect_box(x + 190, y + 96, 68, 34, "Badge", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=6, title_size=11))
    b.append(_txt(x + 143, y + 164, "Removed from flow (Box 3 shifts left).", size=11, color=PAL["clay"], bold=True, anchor="middle"))
    b.append(_txt(x + 143, y + 184, "Anchored to nearest non-static ancestor.", size=10.5, color=PAL["muted"], anchor="middle"))

    # Card 4: fixed
    x, y = 36, 98 + ch + 18
    b.append(_card(x, y, cw, ch, "4. position: fixed", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    b.append(rect_box(x + 18, y + 42, 250, 102, fill=PAL["bg"], stroke=PAL["slate"], rx=8))
    b.append(_txt(x + 28, y + 58, "Browser Viewport (Scrolls underneath)", size=9.8, color=PAL["slate"], bold=True))
    b.append(f'<rect x="{x+30}" y="{y+68}" width="150" height="12" rx="4" fill="{PAL["rail"]}"/>')
    b.append(f'<rect x="{x+30}" y="{y+88}" width="120" height="12" rx="4" fill="{PAL["rail"]}"/>')
    b.append(f'<rect x="{x+30}" y="{y+108}" width="140" height="12" rx="4" fill="{PAL["rail"]}"/>')
    b.append(rect_box(x + 186, y + 104, 72, 30, "Chat FAB", fill=PAL["slate"], stroke=PAL["slate"], title_color="#FFFFFF", rx=14, title_size=10.5))
    b.append(_txt(x + 143, y + 164, "Pinned to viewport (ignores scrolling).", size=11, color=PAL["slate"], bold=True, anchor="middle"))
    b.append(_txt(x + 143, y + 184, "Ideal for floating navbars & chat buttons.", size=10.5, color=PAL["muted"], anchor="middle"))

    # Card 5: sticky
    x, y = 36 + cw + gap, 98 + ch + 18
    b.append(_card(x, y, cw, ch, "5. position: sticky", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))
    b.append(rect_box(x + 18, y + 42, 250, 102, fill=PAL["bg"], stroke=PAL["ochre"], rx=8))
    b.append(rect_box(x + 26, y + 50, 234, 28, "Sticky Section Header (top: 0)", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=5, title_size=10.8))
    b.append(f'<rect x="{x+32}" y="{y+88}" width="210" height="10" rx="4" fill="{PAL["rail"]}"/>')
    b.append(f'<rect x="{x+32}" y="{y+106}" width="180" height="10" rx="4" fill="{PAL["rail"]}"/>')
    b.append(f'<rect x="{x+32}" y="{y+124}" width="195" height="10" rx="4" fill="{PAL["rail"]}"/>')
    b.append(_txt(x + 143, y + 164, "Hybrid: relative → fixed at threshold!", size=11, color=PAL["ochre"], bold=True, anchor="middle"))
    b.append(_txt(x + 143, y + 184, "Requires a threshold (e.g., top: 0px).", size=10.5, color=PAL["muted"], anchor="middle"))

    # Card 6: Quick Reference Matrix
    x, y = 36 + 2 * (cw + gap), 98 + ch + 18
    b.append(_card(x, y, cw, ch, "Anchor & Stacking Summary", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))
    b.append(table_svg(
        x + 12, y + 42, [82, 86, 94],
        ["Mode", "In Flow?", "Reference"],
        [
            ["static", "Yes", "Normal flow"],
            ["relative", "Yes", "Self origin"],
            ["absolute", "No", "Pos. parent"],
            ["fixed", "No", "Viewport"],
            ["sticky", "Yes", "Scroll box"],
        ],
        row_h=24,
        header_fill=PAL["moss_bg"],
    ))

    svg = wrap_svg("WEB-3.3", "CSS Positioning Schemes Compared", "Visual comparison of static, relative, absolute, fixed, and sticky positioning inside viewport & parent boxes", "\n  ".join(b))
    return _meta(
        "web-css-positioning", "sub-web", "sub-web-u3", "WEB-3.3",
        "CSS Positioning Modes (static to sticky)",
        "Visual comparison of all five CSS position values (static, relative, absolute, fixed, sticky) showing document flow behavior, anchor containers, and scroll pinning.",
        ["css-positioning", "static", "relative", "absolute", "fixed", "sticky"],
        svg,
    )


def _d27_css_flexbox_animations():
    b = []
    # Top Card: Flexbox Main-Axis vs Cross-Axis (y=98..322)
    b.append(_card(36, 98, 888, 224, "CSS Flexbox Coordinate System  (display: flex; flex-direction: row;)", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Flex container wireframe (left/center x=58..604)
    b.append(f'<rect x="92" y="156" width="496" height="142" rx="12" fill="{PAL["bg"]}" stroke="{PAL["moss"]}" stroke-width="2" stroke-dasharray="6,3"/>')
    b.append(_txt(106, 174, "Flex Container", size=11, color=PAL["moss"], bold=True, mono=True))

    # Main Axis Arrow (horizontal)
    b.append(arrow(96, 144, 586, 144, color=PAL["moss"], marker="arr-moss", label="Main Axis  →  justify-content", label_dy=-7, width=2.4))
    # Cross Axis Arrow (vertical)
    b.append(arrow(72, 158, 72, 296, color=PAL["clay"], marker="arr-clay", width=2.4))
    b.append(_txt(52, 228, "Cross", size=10.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(52, 242, "Axis", size=10.5, color=PAL["clay"], bold=True, mono=True, anchor="middle"))

    # 3 Flex Items evenly spaced
    for i, ix in enumerate([128, 286, 444]):
        b.append(rect_box(ix, 190, 108, 86, f"Item {i+1}", "flex: 1", fill=PAL["moss_bg"] if i == 1 else PAL["card"], stroke=PAL["moss"], title_color=PAL["moss"], rx=9, title_size=13))

    # Right Alignment Cheat-Sheet inside Top Card (x=610..908)
    b.append(rect_box(610, 144, 298, 156, fill=PAL["slate_bg"], stroke=PAL["slate_bd"], rx=10))
    b.append(_txt(624, 166, "Alignment Properties:", size=11.5, color=PAL["slate"], bold=True))
    b.append(_txt(624, 188, "justify-content (Main Axis):", size=11, color=PAL["moss"], bold=True, mono=True))
    b.append(_txt(624, 206, "  flex-start | center | space-between", size=10.5, color=PAL["ink2"], mono=True))
    b.append(_txt(624, 230, "align-items (Cross Axis):", size=11, color=PAL["clay"], bold=True, mono=True))
    b.append(_txt(624, 248, "  stretch | center | flex-end", size=10.5, color=PAL["ink2"], mono=True))
    b.append(_txt(624, 276, "Note: flex-direction: column swaps", size=10.5, color=PAL["muted"]))
    b.append(_txt(624, 291, "Main (↓) and Cross (→) axes!", size=10.5, color=PAL["muted"]))

    # Bottom Card: @keyframes Timeline (y=336..518)
    b.append(_card(36, 336, 888, 182, "CSS @keyframes Animation Timeline  (0% → 50% → 100%)", hdr_fill=PAL["clay_bg"], hdr_color=PAL["clay"]))

    # Timeline Track
    b.append(_wire([(96, 404), (864, 404)], color=PAL["border_strong"], width=4))
    b.append(arrow(280, 404, 412, 404, color=PAL["clay"], marker="arr-clay", width=2.4))
    b.append(arrow(548, 404, 680, 404, color=PAL["moss"], marker="arr-moss", width=2.4))

    # 3 Keyframe State Nodes
    kf_nodes = [
        (164, "0%  (from)", "opacity: 0;\ntranslateY(16px)", PAL["rail"], PAL["muted"], PAL["ink2"]),
        (480, "50%  (Midpoint)", "opacity: 0.7;\nscale(1.06)", PAL["ochre_bg"], PAL["ochre"], PAL["ochre"]),
        (796, "100%  (to)", "opacity: 1;\ntranslateY(0)", PAL["moss_bg"], PAL["moss"], PAL["moss"]),
    ]
    for kx, pct, css, fl, st, tc in kf_nodes:
        b.append(f'<circle cx="{kx}" cy="404" r="7" fill="{st}"/>')
        b.append(_pill(kx - 60, 376, 120, 22, pct, fill=fl, stroke=st, color=tc, size=10.8))
        b.append(rect_box(kx - 92, 420, 184, 52, css, fill=fl, stroke=st, title_color=tc, rx=8, title_size=11, mono=True))

    b.append(_pill(136, 482, 688, 26, "animation: slideIn  0.6s  ease-out  0s  1  forwards;   /* name duration timing delay count fill */", fill=PAL["bg"], stroke=PAL["clay_bd"], color=PAL["clay"], size=11))

    svg = wrap_svg("WEB-3.4", "CSS Flexbox Axes & @keyframes Timeline", "Flexbox Main-Axis vs Cross-Axis alignment paired with CSS @keyframes 0% → 50% → 100% animation flow", "\n  ".join(b))
    return _meta(
        "web-css-flexbox-animations", "sub-web", "sub-web-u3", "WEB-3.4",
        "CSS Flexbox Axes & @keyframes Animations",
        "Flexbox layout coordinate system (Main Axis justify-content vs Cross Axis align-items) paired with a 0% → 50% → 100% CSS @keyframes animation timeline.",
        ["flexbox", "justify-content", "align-items", "keyframes", "css-animations"],
        svg,
    )


def _d28_bootstrap_12col_grid():
    b = []
    # Top Card: 12-Column Visual Grid Ruler & Responsive Rows (y=98..348)
    b.append(_card(36, 98, 888, 250, "Bootstrap 12-Column Responsive Grid System  (.container > .row > .col-*)", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))

    gx, gw = 148, 756
    col_w = gw / 12.0  # 63.0px per column
    # 12 Vertical guide columns
    for i in range(12):
        cx = gx + i * col_w
        b.append(f'<rect x="{cx+2:.1f}" y="138" width="{col_w-4:.1f}" height="198" rx="4" fill="{PAL["rail"]}" opacity="0.55"/>')
        b.append(_txt(cx + col_w / 2, 152, str(i + 1), size=10, color=PAL["muted"], bold=True, mono=True, anchor="middle"))

    # Row 1: Mobile (<768px) col-12
    b.append(_txt(52, 182, "Mobile (xs)", size=11, color=PAL["clay"], bold=True))
    b.append(rect_box(gx + 2, 162, gw - 4, 32, "col-12  (Full 12 Columns — 100% Width)", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=6, title_size=11.5, mono=True))

    # Row 2: Tablet (≥768px) col-md-6 + col-md-6
    b.append(_txt(52, 224, "Tablet (md)", size=11, color=PAL["ochre"], bold=True))
    for k in range(2):
        rx = gx + k * (6 * col_w) + 2
        b.append(rect_box(rx, 204, 6 * col_w - 4, 32, "col-md-6  (50%)", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=6, title_size=11.5, mono=True))

    # Row 3: Desktop (≥992px) col-lg-4 x 3
    b.append(_txt(52, 266, "Desktop (lg)", size=11, color=PAL["moss"], bold=True))
    for k in range(3):
        rx = gx + k * (4 * col_w) + 2
        b.append(rect_box(rx, 246, 4 * col_w - 4, 32, "col-lg-4  (33.3%)", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=6, title_size=11.5, mono=True))

    # Row 4: Asymmetric 8 + 4
    b.append(_txt(52, 308, "Layout (8+4)", size=11, color=PAL["slate"], bold=True))
    b.append(rect_box(gx + 2, 288, 8 * col_w - 4, 32, "col-lg-8  (Main Content — 66.7%)", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=6, title_size=11.5, mono=True))
    b.append(rect_box(gx + 8 * col_w + 2, 288, 4 * col_w - 4, 32, "col-lg-4 (Aside)", fill=PAL["card"], stroke=PAL["slate"], title_color=PAL["slate"], rx=6, title_size=11.5, mono=True))

    # Bottom Breakpoints Table (y=360..518)
    b.append(table_svg(
        36, 360, [118, 176, 154, 176, 264],
        ["Class Prefix", "Target Viewport", "Min Width", "Container Width", "Mobile-First Behavior"],
        [
            ["col-*", "Extra Small (Phones)", "< 576px", "100% (fluid)", "Base mobile rule (no infix)"],
            ["col-sm-*", "Small (Landscape)", "≥ 576px", "540px", "Applies at sm & larger screens"],
            ["col-md-*", "Medium (Tablets)", "≥ 768px", "720px", "Typical 2-column card split"],
            ["col-lg-*", "Large (Laptops)", "≥ 992px", "960px", "Typical 3-col / 8+4 sidebar"],
            ["col-xl-*", "Extra Large (Desktop)", "≥ 1200px", "1140px", "Wide dashboards & grids"],
        ],
        row_h=26,
        header_fill=PAL["moss_bg"],
    ))

    svg = wrap_svg("WEB-3.5", "Bootstrap 12-Column Responsive Grid", "Mobile-first 12-column grid tracks (col-12, col-md-6, col-lg-4) and sm / md / lg / xl breakpoints", "\n  ".join(b))
    return _meta(
        "web-bootstrap-12col-grid", "sub-web", "sub-web-u3", "WEB-3.5",
        "Bootstrap 12-Column Responsive Grid",
        "Visual blueprint of Bootstrap's 12-column responsive grid showing col-12, col-md-6, col-lg-4, and 8+4 asymmetric layouts across sm, md, lg, and xl breakpoints.",
        ["bootstrap", "responsive-grid", "12-column", "breakpoints", "mobile-first"],
        svg,
    )


def _d29_dom_tree_events():
    b = []
    # Left Card: HTML DOM Tree + Event Bubbling (x=36..524)
    b.append(_card(36, 98, 488, 420, "HTML DOM Node Tree & Event Bubbling", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Nodes
    b.append(rect_box(188, 140, 146, 34, "document (Root)", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=8, title_size=12, mono=True))
    b.append(rect_box(204, 198, 114, 34, "<html>", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=8, title_size=12, mono=True))
    b.append(rect_box(76, 260, 108, 34, "<head>", fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["ink2"], rx=8, title_size=12, mono=True))
    b.append(rect_box(274, 260, 114, 34, "<body>", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=8, title_size=12, mono=True))
    b.append(rect_box(76, 326, 108, 34, "<title>", fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["muted"], rx=8, title_size=11.5, mono=True))
    b.append(rect_box(258, 326, 146, 34, '<div id="form">', fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=8, title_size=11.5, mono=True))
    b.append(rect_box(164, 398, 116, 36, "<p>Msg</p>", fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["ink"], rx=8, title_size=11.5, mono=True))
    b.append(rect_box(310, 398, 142, 36, "<button>Submit", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=8, title_size=11.5, mono=True))

    # Downward Tree Edges
    b.append(arrow(261, 174, 261, 196, color=PAL["ink2"]))
    b.append(arrow(234, 232, 138, 258, color=PAL["ink2"]))
    b.append(arrow(288, 232, 324, 258, color=PAL["ink2"]))
    b.append(arrow(130, 294, 130, 324, color=PAL["ink2"]))
    b.append(arrow(331, 294, 331, 324, color=PAL["ink2"]))
    b.append(arrow(304, 360, 232, 396, color=PAL["ink2"]))
    b.append(arrow(358, 360, 378, 396, color=PAL["ink2"]))

    # Event Bubbling Path (Upward dashed clay arrows along right edge)
    b.append(f'<path d="M 456,414 C 492,414 492,344 410,344" fill="none" stroke="{PAL["clay"]}" stroke-width="2" stroke-dasharray="5,3" marker-end="url(#arr-clay)"/>')
    b.append(f'<path d="M 412,334 C 482,330 482,278 394,278" fill="none" stroke="{PAL["clay"]}" stroke-width="2" stroke-dasharray="5,3" marker-end="url(#arr-clay)"/>')
    b.append(f'<path d="M 394,268 C 472,260 472,216 324,216" fill="none" stroke="{PAL["clay"]}" stroke-width="2" stroke-dasharray="5,3" marker-end="url(#arr-clay)"/>')
    b.append(f'<path d="M 324,206 C 452,198 452,158 340,158" fill="none" stroke="{PAL["clay"]}" stroke-width="2" stroke-dasharray="5,3" marker-end="url(#arr-clay)"/>')
    b.append(_pill(386, 114, 126, 22, "Event Bubbling ↑", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=10.5))

    b.append(rect_box(54, 452, 452, 50, fill=PAL["bg"], stroke=PAL["clay_bd"], rx=9))
    b.append(_txt(280, 472, "Bubbling: button → div → body → html → document", size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(_txt(280, 492, "Halt upward propagation with:  e.stopPropagation()", size=10.8, color=PAL["ink2"], mono=True, anchor="middle"))

    # Right Card: JS Form Validation Flow (x=540..924)
    b.append(_card(540, 98, 384, 420, "JavaScript Form Validation Flow", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))

    b.append(rect_box(608, 142, 248, 42, "1. User clicks Submit Button", "Fires 'submit' event on <form>", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=9, title_size=11.5))
    b.append(arrow(732, 184, 732, 208, color=PAL["ink2"]))

    b.append(rect_box(580, 210, 304, 46, "2. Inspect DOM Inputs", "email.value.includes('@') && name !== ''", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=9, title_size=11.5, mono=False))
    b.append(arrow(732, 256, 732, 282, color=PAL["ink2"]))

    b.append(diamond(732, 322, 82, 38, "All Fields\nValid?", fill=PAL["ochre_bg"], stroke=PAL["ochre"]))

    # Left branch: NO -> preventDefault()
    b.append(_wire([(650, 322), (618, 322), (618, 382)], color=PAL["clay"], width=2))
    b.append(arrow(618, 372, 618, 396, color=PAL["clay"], marker="arr-clay"))
    b.append(_txt(630, 314, "NO", size=11, color=PAL["clay"], bold=True, mono=True, anchor="middle"))
    b.append(rect_box(556, 400, 158, 66, "e.preventDefault()", "Show error in <p>", fill=PAL["brick_bg"], stroke=PAL["brick"], title_color=PAL["brick"], rx=9, title_size=11, mono=True))

    # Right branch: YES -> Submit
    b.append(_wire([(814, 322), (836, 322), (836, 382)], color=PAL["moss"], width=2))
    b.append(arrow(836, 372, 836, 396, color=PAL["moss"], marker="arr-moss"))
    b.append(_txt(826, 314, "YES", size=11, color=PAL["moss"], bold=True, mono=True, anchor="middle"))
    b.append(rect_box(748, 400, 158, 66, "Submit to Server", "Send POST payload", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=9, title_size=11.5))

    b.append(_txt(732, 496, "Client validation improves UX; always re-validate on server!", size=10.5, color=PAL["muted"], anchor="middle"))

    svg = wrap_svg("WEB-4.1", "HTML DOM Tree, Event Bubbling & JS Validation", "Document Object Model hierarchy with bottom-up event bubbling and client-side form validation flow", "\n  ".join(b))
    return _meta(
        "web-dom-tree-events", "sub-web", "sub-web-u4", "WEB-4.1",
        "HTML DOM Tree, Event Bubbling & Validation",
        "Visual HTML DOM tree (document → html → body → div → p/button) with upward event bubbling arrows paired with a JavaScript form validation flowchart.",
        ["dom-tree", "event-bubbling", "javascript", "form-validation", "preventDefault"],
        svg,
    )


def _d30_jquery_pipeline():
    b = []
    # Top Card: Core jQuery Syntax Anatomy (y=98..244)
    b.append(_card(36, 98, 888, 146, "jQuery Core Syntax Anatomy:  $(selector).action()", hdr_fill=PAL["moss_bg"], hdr_color=PAL["moss"]))

    # Oversized color-coded tokens
    b.append(rect_box(84, 144, 62, 44, "$", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=9, title_size=20, mono=True))
    b.append(rect_box(164, 144, 224, 44, '(".card")', fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=9, title_size=17, mono=True))
    b.append(rect_box(406, 144, 286, 44, ".fadeToggle(300);", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], rx=9, title_size=17, mono=True))
    b.append(_pill(714, 152, 190, 28, "Write Less, Do More", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], mono=False, size=11.5))

    # Pointer callouts underneath
    b.append(arrow(115, 208, 115, 190, color=PAL["clay"], marker="arr-clay"))
    b.append(_txt(115, 226, "jQuery() Alias", size=11.2, color=PAL["clay"], bold=True, anchor="middle"))

    b.append(arrow(276, 208, 276, 190, color=PAL["moss"], marker="arr-moss"))
    b.append(_txt(276, 226, "CSS Selector (#id, .cls, tag)", size=11.2, color=PAL["moss"], bold=True, anchor="middle"))

    b.append(arrow(549, 208, 549, 190, color=PAL["slate"], marker="arr-slate"))
    b.append(_txt(549, 226, "Action / Event / Effect Method", size=11.2, color=PAL["slate"], bold=True, anchor="middle"))

    # Bottom-Left Card: Document Ready & Event/Effects Pattern (x=36..472, y=258..518)
    b.append(_card(36, 258, 436, 260, "Lifecycle Wrapper & Common Effects", hdr_fill=PAL["slate_bg"], hdr_color=PAL["slate"]))
    b.append(rect_box(54, 300, 400, 134, fill=PAL["bg"], stroke=PAL["border"], rx=9))
    b.append(_code_lines(66, 322, [
        ("$(document).ready(function() {", PAL["slate"]),
        ('  $("#toggleBtn").click(function() {', PAL["moss"]),
        ('    $(".notes").fadeToggle(300);', PAL["clay"]),
        ("  });", PAL["moss"]),
        ("});", PAL["slate"]),
        ("// Shorthand: $(function() { ... });", PAL["muted"]),
    ], line_h=19, size=11.5))

    b.append(_pill(54, 448, 126, 26, ".hide() / .show()", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=10.5))
    b.append(_pill(190, 448, 134, 26, ".fadeIn() / .Out()", fill=PAL["clay_bg"], stroke=PAL["clay_bd"], color=PAL["clay"], size=10.5))
    b.append(_pill(334, 448, 120, 26, ".slideToggle()", fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], color=PAL["ochre"], size=10.5))
    b.append(_txt(254, 498, "Waits until HTML DOM is parsed before binding events.", size=10.8, color=PAL["muted"], anchor="middle"))

    # Bottom-Right Card: Method Chaining Pipeline (x=490..924, y=258..518)
    b.append(_card(490, 258, 434, 260, "Fluent Method Chaining Pipeline", hdr_fill=PAL["ochre_bg"], hdr_color=PAL["ochre"]))

    # 3 Chained stages returning `this`
    b.append(rect_box(510, 314, 114, 58, '$("#box")', "Query DOM once", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], rx=9, title_size=12, mono=True))
    b.append(arrow(624, 343, 654, 343, color=PAL["ink2"]))
    b.append(rect_box(658, 314, 118, 58, '.css(...)', "Returns this", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], rx=9, title_size=12, mono=True))
    b.append(arrow(776, 343, 804, 343, color=PAL["ink2"]))
    b.append(rect_box(808, 314, 100, 58, '.slideUp()', "Queued effect", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], rx=9, title_size=11.5, mono=True))

    # Return-this feedback arc label
    b.append(_pill(510, 392, 398, 28, '$("#box").css("color","#2D4F38").slideUp(400).slideDown(400);', fill=PAL["bg"], stroke=PAL["border_strong"], color=PAL["ink"], size=10.2))

    b.append(rect_box(510, 432, 398, 70, fill=PAL["moss_bg"], stroke=PAL["moss_bd"], rx=9))
    b.append(_txt(524, 454, "Why Chaining is Faster:", size=11.5, color=PAL["moss"], bold=True))
    b.append(_txt(524, 474, "• Every setter/effect returns the same jQuery collection.", size=10.8, color=PAL["ink2"]))
    b.append(_txt(524, 492, "• Avoids repeated DOM lookups for the same #box element.", size=10.8, color=PAL["ink2"]))

    svg = wrap_svg("WEB-4.2", "jQuery Selector, Events & Chaining Pipeline", "Anatomy of $(selector).action(), $(document).ready() lifecycle, effects, and fluent method chaining", "\n  ".join(b))
    return _meta(
        "web-jquery-pipeline", "sub-web", "sub-web-u4", "WEB-4.2",
        "jQuery Syntax, Effects & Method Chaining",
        "Visual anatomy of jQuery $(selector).action() syntax, $(document).ready() event binding, built-in hide/fade/slide effects, and single-lookup fluent method chaining.",
        ["jquery", "selectors", "method-chaining", "events", "dom-manipulation"],
        svg,
    )


def get_elec_web_diagrams() -> list[dict]:
    """Return all 30 Warm-Editorial SVG diagrams (18 Digital Electronics + 12 Web Designing)."""
    return [
        # Digital Electronics (18)
        _d01_number_systems(),
        _d02_twos_complement(),
        _d03_binary_gray_converter(),
        _d04_logic_gates_atlas(),
        _d05_universal_gates(),
        _d06_demorgan_bubbles(),
        _d07_kmap_2_3_var(),
        _d08_kmap_4_var_wrap(),
        _d09_ic_74xx_pinouts(),
        _d10_half_full_adder(),
        _d11_half_full_subtractor(),
        _d12_nibble_adder_subtractor(),
        _d13_parity_gen_checker(),
        _d14_mux_4to1(),
        _d15_demux_1to4(),
        _d16_bcd_7segment_7447(),
        _d17_decoder_74138_encoder(),
        _d18_comparator_7485(),
        # Web Designing (12)
        _d19_html5_semantic_layout(),
        _d20_html_table_anatomy(),
        _d21_iframe_nesting(),
        _d22_html5_forms_controls(),
        _d23_http_get_vs_post(),
        _d24_css_box_model(),
        _d25_css_specificity(),
        _d26_css_positioning(),
        _d27_css_flexbox_animations(),
        _d28_bootstrap_12col_grid(),
        _d29_dom_tree_events(),
        _d30_jquery_pipeline(),
    ]
