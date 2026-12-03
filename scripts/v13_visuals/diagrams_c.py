"""22 Warm-Editorial technical SVG diagrams for C Programming (FY BCA Science Sem I, sub-c).

Uses shared primitives from scripts.v13_visuals.svg_kit.
All SVGs use viewBox 960x560, legible fonts >= 11px, and clean non-overlapping layouts.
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
    oval,
    parallelogram,
    table_svg,
)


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
        "subjectId": "sub-c",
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


def _txt(x, y, text, size=12, color=None, weight="400", anchor="start", mono=False):
    color = color or PAL["ink"]
    font = FONT_MONO if mono else FONT_SANS
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" '
        f'font-size="{size}" font-weight="{weight}" fill="{color}">{esc(text)}</text>'
    )


def _pill(x, y, w, h, text, fill=None, stroke=None, color=None, size=11.5, mono=True):
    fill = fill or PAL["moss_bg"]
    stroke = stroke or PAL["moss_bd"]
    color = color or PAL["moss"]
    font = FONT_MONO if mono else FONT_SANS
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2:.1f}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        f'<text x="{x+w/2}" y="{y+h/2+4}" text-anchor="middle" font-family="{font}" '
        f'font-size="{size}" font-weight="700" fill="{color}">{esc(text)}</text>'
    )


def _card(x, y, w, h, header="", header_fill=None, header_color=None, border=None, rx=12):
    header_fill = header_fill or PAL["rail"]
    header_color = header_color or PAL["ink"]
    border = border or PAL["border_strong"]
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{PAL["card"]}" stroke="{border}" stroke-width="1.5"/>'
    ]
    if header:
        hh = 32
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="{rx}" fill="{header_fill}"/>'
        )
        out.append(
            f'<rect x="{x}" y="{y+hh-rx}" width="{w}" height="{rx}" fill="{header_fill}"/>'
        )
        out.append(
            f'<line x1="{x}" y1="{y+hh}" x2="{x+w}" y2="{y+hh}" stroke="{border}" stroke-width="1.2"/>'
        )
        out.append(
            f'<text x="{x+14}" y="{y+21}" font-family="{FONT_SANS}" font-size="13" '
            f'font-weight="700" fill="{header_color}">{esc(header)}</text>'
        )
    return "\n  ".join(out)


def _poly_arrow(points: list[tuple[float, float]], color=None, marker="arr", width=2, dashed=False):
    color = color or PAL["ink2"]
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return (
        f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}"'
        f'{dash} stroke-linejoin="round" marker-end="url(#{marker})"/>'
    )


# ---------------------------------------------------------------------------
# UNIT 1: Problem Solving, Compilation, Flowcharts, Basics, Types & Operators
# ---------------------------------------------------------------------------

def _d01_unit1_map() -> dict:
    stages = [
        (
            "1. Problem Solving",
            "Analyze & Decompose",
            PAL["moss_bg"],
            PAL["moss"],
            PAL["moss_bd"],
            ["Define I/O specs", "Identify constraints", "Top-down design", "Edge-case testing"],
            "Deliverable: Spec",
        ),
        (
            "2. Algorithms",
            "Step-by-Step Logic",
            PAL["slate_bg"],
            PAL["slate"],
            PAL["slate_bd"],
            ["Finite & definite", "Language-neutral", "Pseudocode steps", "Time / Space cost"],
            "Deliverable: Steps",
        ),
        (
            "3. Flowcharts",
            "Visual Control Flow",
            PAL["ochre_bg"],
            PAL["ochre"],
            PAL["ochre_bd"],
            ["ANSI ISO shapes", "Terminal & I/O", "Decision branches", "Dry-run trace"],
            "Deliverable: Chart",
        ),
        (
            "4. C Program",
            "Tokens & Structure",
            PAL["clay_bg"],
            PAL["clay"],
            PAL["clay_bd"],
            ["#include / main()", "Keywords & types", "scanf() / printf()", "GCC build chain"],
            "Deliverable: .c file",
        ),
        (
            "5. Operators",
            "Expressions & Eval",
            PAL["moss_bg"],
            PAL["moss"],
            PAL["moss_bd"],
            ["Arithmetic / Rel", "Logical & Bitwise", "Precedence ladder", "Type casting"],
            "Deliverable: Result",
        ),
    ]
    parts = []
    w, gap, start_x = 158, 24, 38
    for idx, (title, sub, bg, col, bd, bullets, foot) in enumerate(stages):
        x = start_x + idx * (w + gap)
        parts.append(rect_box(x, 108, w, 74, title, sub, fill=bg, stroke=col, title_color=col, title_size=13))
        if idx < len(stages) - 1:
            parts.append(arrow(x + w + 2, 145, x + w + gap - 2, 145, color=PAL["ink2"], marker="arr"))
        # Vertical connector
        cx = x + w / 2
        parts.append(arrow(cx, 182, cx, 214, color=col, marker="arr"))
        # Detail card
        parts.append(f'<rect x="{x}" y="218" width="{w}" height="202" rx="12" fill="{PAL["card"]}" stroke="{bd}" stroke-width="1.5"/>')
        parts.append(f'<rect x="{x}" y="218" width="{w}" height="6" rx="3" fill="{col}"/>')
        for b_i, btxt in enumerate(bullets):
            by = 250 + b_i * 34
            parts.append(f'<circle cx="{x+16}" cy="{by-4}" r="3" fill="{col}"/>')
            parts.append(_txt(x + 26, by, btxt, size=11.5, color=PAL["ink"]))
        parts.append(f'<line x1="{x+12}" y1="382" x2="{x+w-12}" y2="382" stroke="{PAL["border"]}" stroke-width="1"/>')
        parts.append(_txt(cx, 405, foot, size=11, color=col, weight="700", anchor="middle", mono=True))

    # Bottom synthesis strip
    parts.append(f'<rect x="38" y="442" width="886" height="68" rx="12" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.4"/>')
    parts.append(_pill(54, 462, 118, 28, "UNIT 1 FLOW", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"]))
    parts.append(_txt(188, 472, "From Human Idea to Machine Binary: Think in Algorithms, Verify in Flowcharts, Express in C.", size=13, color=PAL["ink"], weight="700"))
    parts.append(_txt(188, 494, "Exam Focus: Algorithm properties (5), Flowchart drawing, Data type sizes/specifiers, Operator precedence & associativity.", size=11.5, color=PAL["ink2"]))

    svg = wrap_svg(
        "C-1.1",
        "Unit 1 Concept Map: Problem Solving to C Expressions",
        "End-to-end roadmap from problem specification through algorithms, flowcharts, C syntax, and operators",
        "\n  ".join(parts),
    )
    return _meta(
        "c-unit1-map",
        "sub-c-u1",
        "C-1.1",
        "Unit 1 Concept Map: Problem Solving to C Expressions",
        "Conceptual progression from problem analysis and algorithms to flowcharts, C program structure, and operator evaluation.",
        ["unit1", "concept-map", "problem-solving", "algorithms", "flowcharts", "operators"],
        svg,
    )


def _d02_compilation_pipeline() -> dict:
    parts = []
    # Top artifact pills
    artifacts = [
        ("prog.c", "Source Code", PAL["moss_bg"], PAL["moss"]),
        ("prog.i", "Expanded C", PAL["slate_bg"], PAL["slate"]),
        ("prog.s", "Assembly", PAL["ochre_bg"], PAL["ochre"]),
        ("prog.o", "Object (ELF)", PAL["clay_bg"], PAL["clay"]),
        ("prog.exe", "Executable", PAL["moss_bg"], PAL["moss"]),
    ]
    ax_list = [36, 224, 412, 600, 788]
    aw = 136
    for i, (fname, sub, bg, col) in enumerate(artifacts):
        ax = ax_list[i]
        parts.append(rect_box(ax, 102, aw, 56, fname, sub, fill=bg, stroke=col, title_color=col, title_size=14, mono=True))
        if i < len(artifacts) - 1:
            parts.append(arrow(ax + aw + 3, 130, ax_list[i + 1] - 3, 130, color=PAL["ink2"], marker="arr"))

    # 4 Stage Cards beneath arrows
    stages = [
        (
            "1. Preprocessor (cpp)",
            "gcc -E prog.c -o prog.i",
            PAL["moss"],
            PAL["moss_bg"],
            PAL["moss_bd"],
            ["Expands #include headers", "Substitutes #define macros", "Strips /* comments */"],
            "Errors: missing header",
        ),
        (
            "2. Compiler (cc1)",
            "gcc -S prog.i -o prog.s",
            PAL["slate"],
            PAL["slate_bg"],
            PAL["slate_bd"],
            ["Lexical & Syntax parsing", "Type checking & AST", "Generates CPU assembly"],
            "Errors: Syntax / Type",
        ),
        (
            "3. Assembler (as)",
            "gcc -c prog.s -o prog.o",
            PAL["ochre"],
            PAL["ochre_bg"],
            PAL["ochre_bd"],
            ["Mnemonics -> Opcodes", "Produces binary object", "Unresolved symbol table"],
            "Errors: Invalid ASM",
        ),
        (
            "4. Linker (ld)",
            "gcc prog.o -o prog.exe",
            PAL["clay"],
            PAL["clay_bg"],
            PAL["clay_bd"],
            ["Links libc (printf/scanf)", "Merges multiple .o files", "Binds final addresses"],
            "Errors: Undefined ref",
        ),
    ]
    sw, sgap = 208, 18
    for idx, (title, flag, col, bg, bd, items, err) in enumerate(stages):
        sx = 36 + idx * (sw + sgap)
        # Connector up to transition arrow
        mid_top = (ax_list[idx] + aw + ax_list[idx + 1]) / 2
        parts.append(f'<line x1="{mid_top}" y1="138" x2="{sx + sw/2}" y2="188" stroke="{col}" stroke-width="1.6" stroke-dasharray="4,3"/>')
        parts.append(_card(sx, 190, sw, 178, title, header_fill=bg, header_color=col, border=bd))
        parts.append(_pill(sx + 10, 232, sw - 20, 24, flag, fill=PAL["rail"], stroke=PAL["border_strong"], color=PAL["ink"], size=11))
        for j, it in enumerate(items):
            parts.append(_txt(sx + 14, 278 + j * 22, f"• {it}", size=11.5, color=PAL["ink"]))
        parts.append(f'<line x1="{sx+10}" y1="336" x2="{sx+sw-10}" y2="336" stroke="{PAL["border"]}"/>')
        parts.append(_txt(sx + sw / 2, 356, err, size=11, color=PAL["brick"], weight="700", anchor="middle", mono=True))

    # Bottom Error Classification Row
    errs = [
        ("Compile-Time Errors", "Caught by Preprocessor/Compiler", "Missing ';', undeclared var,", "syntax or type mismatch", PAL["clay_bg"], PAL["clay"]),
        ("Linker Errors", "Caught by Linker (ld)", "Undefined reference to 'sqrt'", "(missing -lm) or no main()", PAL["ochre_bg"], PAL["ochre"]),
        ("Runtime & Logical Errors", "Occur after .exe runs", "Divide by 0, array out-of-bounds,", "or wrong algorithm formula", PAL["brick_bg"], PAL["brick"]),
    ]
    ew, egap = 282, 21
    for i, (et, esub, ed1, ed2, ebg, ecol) in enumerate(errs):
        ex = 36 + i * (ew + egap)
        parts.append(f'<rect x="{ex}" y="392" width="{ew}" height="114" rx="12" fill="{ebg}" stroke="{ecol}" stroke-width="1.4"/>')
        parts.append(_txt(ex + 14, 418, et, size=13, color=ecol, weight="700"))
        parts.append(_txt(ex + 14, 439, esub, size=11.5, color=PAL["ink2"], weight="600"))
        parts.append(_txt(ex + 14, 464, ed1, size=11, color=PAL["ink"], mono=True))
        parts.append(_txt(ex + 14, 484, ed2, size=11, color=PAL["ink"], mono=True))

    svg = wrap_svg(
        "C-1.2",
        "C Compilation Pipeline: From .c Source to Executable",
        "Four-stage GCC build lifecycle (.c -> .i -> .s -> .o -> .exe) with flags and error taxonomy",
        "\n  ".join(parts),
    )
    return _meta(
        "c-compilation-pipeline",
        "sub-c-u1",
        "C-1.2",
        "C Compilation Pipeline: From .c Source to Executable",
        "Detailed four-stage C compilation flow showing preprocessor, compiler, assembler, and linker outputs, GCC flags, and where errors are detected.",
        ["compilation", "gcc", "preprocessor", "linker", "assembler", "errors"],
        svg,
    )


def _d03_flowchart_symbols() -> dict:
    parts = []
    # 3x2 grid
    cols = [36, 339, 642]
    rows = [104, 316]
    cw, ch = 282, 194

    # 1. Terminal
    x, y = cols[0], rows[0]
    parts.append(_card(x, y, cw, ch, "1. Terminal (Start / Stop)", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    parts.append(oval(x + cw / 2, y + 84, 72, 24, "START / STOP", PAL["moss_bg"], PAL["moss"], PAL["moss"]))
    parts.append(_txt(x + cw / 2, y + 136, "Marks entry and exit points", size=12, color=PAL["ink"], anchor="middle", weight="600"))
    parts.append(_txt(x + cw / 2, y + 158, "Exactly 1 START; 1+ STOP nodes", size=11.5, color=PAL["muted"], anchor="middle"))
    parts.append(_txt(x + cw / 2, y + 178, "C map: main() { ... return 0; }", size=11, color=PAL["moss"], anchor="middle", mono=True))

    # 2. Input / Output
    x, y = cols[1], rows[0]
    parts.append(_card(x, y, cw, ch, "2. Input / Output (I/O)", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(parallelogram(x + cw / 2, y + 84, 152, 46, "READ a, b", PAL["slate_bg"], PAL["slate"]))
    parts.append(_txt(x + cw / 2, y + 136, "Reads input or displays output", size=12, color=PAL["ink"], anchor="middle", weight="600"))
    parts.append(_txt(x + cw / 2, y + 158, "Slanted parallelogram shape", size=11.5, color=PAL["muted"], anchor="middle"))
    parts.append(_txt(x + cw / 2, y + 178, "C map: scanf() / printf()", size=11, color=PAL["slate"], anchor="middle", mono=True))

    # 3. Process
    x, y = cols[2], rows[0]
    parts.append(_card(x, y, cw, ch, "3. Process / Computation", PAL["rail"], PAL["ink"], PAL["border_strong"]))
    parts.append(rect_box(x + 56, y + 60, 170, 48, "sum = a + b", fill=PAL["bg"], stroke=PAL["ink2"], title_size=13, mono=True))
    parts.append(_txt(x + cw / 2, y + 136, "Assignments & arithmetic steps", size=12, color=PAL["ink"], anchor="middle", weight="600"))
    parts.append(_txt(x + cw / 2, y + 158, "Single flow-in, single flow-out", size=11.5, color=PAL["muted"], anchor="middle"))
    parts.append(_txt(x + cw / 2, y + 178, "C map: x = y * 2; i++;", size=11, color=PAL["ink2"], anchor="middle", mono=True))

    # 4. Decision
    x, y = cols[0], rows[1]
    parts.append(_card(x, y, cw, ch, "4. Decision / Branch", PAL["ochre_bg"], PAL["ochre"], PAL["ochre_bd"]))
    parts.append(diamond(x + cw / 2, y + 86, 66, 34, "n % 2 == 0?"))
    parts.append(arrow(x + cw / 2 + 66, y + 86, x + cw - 20, y + 86, PAL["moss"], "arr-moss", "T", 0, -6))
    parts.append(arrow(x + cw / 2 - 66, y + 86, x + 20, y + 86, PAL["clay"], "arr-clay", "F", 0, -6))
    parts.append(_txt(x + cw / 2, y + 142, "Boolean test with 2+ exits", size=12, color=PAL["ink"], anchor="middle", weight="600"))
    parts.append(_txt(x + cw / 2, y + 162, "Always label Yes/No or T/F", size=11.5, color=PAL["muted"], anchor="middle"))
    parts.append(_txt(x + cw / 2, y + 182, "C map: if, switch, while, for", size=11, color=PAL["ochre"], anchor="middle", mono=True))

    # 5. Connectors & Flowlines
    x, y = cols[1], rows[1]
    parts.append(_card(x, y, cw, ch, "5. Flow Lines & Connectors", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(arrow(x + 28, y + 82, x + 106, y + 82, PAL["ink2"], "arr", "Flow", 0, -8))
    # On-page circle
    parts.append(f'<circle cx="{x+152}" cy="{y+82}" r="20" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')
    parts.append(_txt(x + 152, y + 87, "A", size=13, color=PAL["clay"], weight="700", anchor="middle", mono=True))
    # Off-page pentagon
    px, py = x + 226, y + 62
    pts = f"{px-22},{py} {px+22},{py} {px+22},{py+26} {px},{py+42} {px-22},{py+26}"
    parts.append(f'<polygon points="{pts}" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.8"/>')
    parts.append(_txt(px, py + 22, "P2", size=12, color=PAL["ochre"], weight="700", anchor="middle", mono=True))
    parts.append(_txt(x + 152, y + 118, "On-page", size=11, color=PAL["clay"], anchor="middle"))
    parts.append(_txt(px, y + 118, "Off-page", size=11, color=PAL["ochre"], anchor="middle"))
    parts.append(_txt(x + cw / 2, y + 148, "Links distant chart segments", size=12, color=PAL["ink"], anchor="middle", weight="600"))
    parts.append(_txt(x + cw / 2, y + 172, "Avoid crossing flow arrows", size=11.5, color=PAL["muted"], anchor="middle"))

    # 6. Predefined Process
    x, y = cols[2], rows[1]
    parts.append(_card(x, y, cw, ch, "6. Predefined Process", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    bx, by, bw, bh = x + 52, y + 60, 178, 48
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{bx+16}" y1="{by}" x2="{bx+16}" y2="{by+bh}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{bx+bw-16}" y1="{by}" x2="{bx+bw-16}" y2="{by+bh}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(_txt(bx + bw / 2, by + 29, "fact(n)", size=13, color=PAL["moss"], weight="700", anchor="middle", mono=True))
    parts.append(_txt(x + cw / 2, y + 136, "Calls a named subroutine", size=12, color=PAL["ink"], anchor="middle", weight="600"))
    parts.append(_txt(x + cw / 2, y + 158, "Double vertical side bars", size=11.5, color=PAL["muted"], anchor="middle"))
    parts.append(_txt(x + cw / 2, y + 178, "C map: user-defined function", size=11, color=PAL["moss"], anchor="middle", mono=True))

    svg = wrap_svg(
        "C-1.3",
        "Standard ANSI Flowchart Symbols & C Equivalents",
        "Six core ISO 5807 shapes for designing structured algorithms before coding in C",
        "\n  ".join(parts),
    )
    return _meta(
        "c-flowchart-symbols",
        "sub-c-u1",
        "C-1.3",
        "Standard ANSI Flowchart Symbols & C Equivalents",
        "Reference grid of the six standard ANSI flowchart symbols—Terminal, Input/Output, Process, Decision, Connectors, and Predefined Process—with C mappings.",
        ["flowchart", "ansi", "symbols", "algorithm", "design"],
        svg,
    )


def _d04_program_structure() -> dict:
    parts = []
    # Code container on left
    cx, cy, cw, ch = 36, 104, 464, 404
    parts.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="#23201E" stroke="{PAL["ink"]}" stroke-width="1.8"/>')
    parts.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="32" rx="12" fill="#322D2A"/>')
    parts.append(f'<rect x="{cx}" y="{cy+20}" width="{cw}" height="12" fill="#322D2A"/>')
    parts.append(f'<circle cx="{cx+18}" cy="{cy+16}" r="5" fill="#D97757"/>')
    parts.append(f'<circle cx="{cx+36}" cy="{cy+16}" r="5" fill="#E6B84C"/>')
    parts.append(f'<circle cx="{cx+54}" cy="{cy+16}" r="5" fill="#6AA87B"/>')
    parts.append(_txt(cx + 80, cy + 20, "circle_area.c  (ANSI C / C99)", size=11.5, color="#E7E5E4", weight="700", mono=True))

    code_lines = [
        ("01", "/* Circle Area Calculator */", "#A8A29E"),
        ("02", "#include <stdio.h>", "#9AD1A8"),
        ("03", "#define PI 3.14159f", "#9AD1A8"),
        ("04", "float area(float r);", "#F5D08A"),
        ("05", "", "#FAF8F3"),
        ("06", "int main(void) {", "#9BC4E2"),
        ("07", "    float r, ans;", "#FAF8F3"),
        ("08", '    printf("Radius: ");', "#F3B59B"),
        ("09", '    scanf("%f", &r);', "#F3B59B"),
        ("10", "    ans = area(r);", "#FAF8F3"),
        ("11", '    printf("Area = %.2f\\n", ans);', "#F3B59B"),
        ("12", "    return 0;", "#9AD1A8"),
        ("13", "}", "#9BC4E2"),
        ("14", "float area(float r) { return PI*r*r; }", "#F5D08A"),
    ]
    # Highlight bands inside code box
    bands = [
        (1, 3, "#2D4F38", 0.35),
        (4, 4, "#9A6B16", 0.30),
        (6, 6, "#365369", 0.35),
        (7, 7, "#57534E", 0.30),
        (8, 11, "#B2542D", 0.28),
        (12, 14, "#2D4F38", 0.28),
    ]
    line_y0 = cy + 54
    lh = 25
    for s_ln, e_ln, col, op in bands:
        by = line_y0 + (s_ln - 1) * lh - 16
        bh = (e_ln - s_ln + 1) * lh
        parts.append(f'<rect x="{cx+8}" y="{by}" width="{cw-16}" height="{bh}" rx="6" fill="{col}" opacity="{op}"/>')

    for i, (lno, text, col) in enumerate(code_lines):
        ly = line_y0 + i * lh
        parts.append(_txt(cx + 16, ly, lno, size=11.5, color="#78716C", mono=True))
        if text:
            parts.append(_txt(cx + 46, ly, text, size=12, color=col, mono=True))

    # Right side callout annotations
    callouts = [
        (106, 56, 170, "1. Doc & Preprocessor Directives", "#include loads stdio.h; #define creates constant PI", PAL["moss_bg"], PAL["moss"]),
        (170, 52, 224, "2. Global Declaration (Prototype)", "Informs compiler of area()'s signature before main()", PAL["ochre_bg"], PAL["ochre"]),
        (230, 52, 274, "3. main() Entry Point", "OS transfers control here; returns int exit code", PAL["slate_bg"], PAL["slate"]),
        (290, 52, 300, "4. Local Variable Declarations", "Allocates r and ans on main()'s stack frame", PAL["rail"], PAL["ink2"]),
        (350, 74, 360, "5. Formatted I/O & Execution", "scanf(\"%f\", &r) needs address &r; printf displays ans", PAL["clay_bg"], PAL["clay"]),
        (432, 74, 456, "6. Return Status & Subprogram", "return 0 signals success; area() holds modular logic", PAL["moss_bg"], PAL["moss"]),
    ]
    rx, rw = 548, 376
    for cy_box, ch_box, src_y, title, desc, bg, col in callouts:
        parts.append(f'<rect x="{rx}" y="{cy_box}" width="{rw}" height="{ch_box}" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.4"/>')
        parts.append(_txt(rx + 14, cy_box + 22, title, size=12.5, color=col, weight="700"))
        parts.append(_txt(rx + 14, cy_box + 42, desc, size=11.5, color=PAL["ink"]))
        if ch_box >= 70:
            extra = "Every C statement terminates with a semicolon (;)" if "I/O" in title else "Subprograms can be defined after main() if prototyped"
            parts.append(_txt(rx + 14, cy_box + 60, extra, size=11, color=PAL["muted"]))
        parts.append(arrow(cx + cw + 4, src_y, rx - 4, cy_box + ch_box / 2, color=col, marker="arr"))

    svg = wrap_svg(
        "C-1.4",
        "Annotated Structure of a Standard C Program",
        "Six logical sections of a well-formed C source file from preprocessor directives to subprograms",
        "\n  ".join(parts),
    )
    return _meta(
        "c-program-structure",
        "sub-c-u1",
        "C-1.4",
        "Annotated Structure of a Standard C Program",
        "Line-by-line anatomy of a complete C program highlighting preprocessor directives, prototypes, main(), declarations, formatted I/O, and return status.",
        ["structure", "main", "include", "define", "scanf", "printf"],
        svg,
    )


def _d05_datatypes_ruler() -> dict:
    parts = []
    # Visual Byte Ruler Panel (y=102..282)
    parts.append(_card(36, 102, 888, 176, "Proportional Memory Footprint Ruler (1 Cell = 1 Byte = 8 Bits)", PAL["rail"], PAL["ink"]))

    types = [
        ("char", 1, "%c", PAL["moss"], PAL["moss_bg"], "1 Byte (8 bits)"),
        ("short", 2, "%hd", PAL["slate"], PAL["slate_bg"], "2 Bytes (16 bits)"),
        ("int", 4, "%d", PAL["ochre"], PAL["ochre_bg"], "4 Bytes (32 bits)"),
        ("float", 4, "%f", PAL["clay"], PAL["clay_bg"], "4 Bytes (IEEE-754)"),
        ("double", 8, "%lf", PAL["moss"], PAL["moss_bg"], "8 Bytes (IEEE-754)"),
    ]
    bx0 = 134
    unit_w = 64  # 8 bytes = 512px -> ends at 646
    for i, (tname, nbytes, fmt, col, bg, blabel) in enumerate(types):
        ry = 144 + i * 26
        parts.append(_txt(120, ry + 16, tname, size=12.5, color=col, weight="700", anchor="end", mono=True))
        for b in range(nbytes):
            cx = bx0 + b * unit_w
            parts.append(f'<rect x="{cx}" y="{ry}" width="{unit_w-2}" height="21" rx="4" fill="{bg}" stroke="{col}" stroke-width="1.3"/>')
            parts.append(_txt(cx + (unit_w - 2) / 2, ry + 14.5, f"B{b}", size=11, color=col, weight="700", anchor="middle", mono=True))
        parts.append(_txt(bx0 + nbytes * unit_w + 14, ry + 15, blabel, size=11.5, color=PAL["ink2"]))
        parts.append(_pill(846, ry - 1, 62, 22, fmt, fill=bg, stroke=col, color=col, size=11.5))

    # Reference Table (y=292..474)
    headers = ["Data Type", "Bytes", "Format", "Signed Range / Precision", "Unsigned / Example"]
    rows = [
        ["char", "1 B", "%c", "-128 to +127 (ASCII)", "0 to 255  |  'A' (65)"],
        ["short int", "2 B", "%hd", "-32,768 to +32,767", "0 to 65,535  |  %hu"],
        ["int", "4 B", "%d", "-2,147,483,648 to +2.14B", "0 to 4.29B  |  %u"],
        ["float", "4 B", "%f", "~6-7 decimal digits", "3.4e-38 to 3.4e+38"],
        ["double", "8 B", "%lf", "~15-16 decimal digits", "1.7e-308 to 1.7e+308"],
    ]
    parts.append(table_svg(36, 290, [130, 76, 86, 306, 290], headers, rows, row_h=30, header_fill=PAL["moss_bg"]))

    # Footer formula bar
    parts.append(f'<rect x="36" y="478" width="888" height="32" rx="8" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
    parts.append(_txt(480, 498, "Signed n-bit range: -2^(n-1) to 2^(n-1) - 1   |   Use sizeof(type) to query exact bytes on your target compiler.", size=11.5, color=PAL["ochre"], weight="700", anchor="middle", mono=True))

    svg = wrap_svg(
        "C-1.5",
        "C Fundamental Data Types: Byte-Size Ruler & Ranges",
        "Proportional 1B-8B memory footprint, printf/scanf format specifiers, and numeric limits (32/64-bit GCC)",
        "\n  ".join(parts),
    )
    return _meta(
        "c-datatypes-ruler",
        "sub-c-u1",
        "C-1.5",
        "C Fundamental Data Types: Byte-Size Ruler & Ranges",
        "Visual byte-size comparison of char, short, int, float, and double with format specifiers (%c, %hd, %d, %f, %lf) and signed/unsigned ranges.",
        ["datatypes", "sizeof", "format-specifiers", "int", "float", "double", "char"],
        svg,
    )


def _d06_operator_precedence() -> dict:
    parts = []
    tiers = [
        ("1", "()  []  ->  .", "Postfix / Grouping", "L -> R", False),
        ("2", "++  --  !  ~  (type)  *  &", "Unary Operators", "R -> L", True),
        ("3", "*   /   %", "Multiplicative", "L -> R", False),
        ("4", "+   -", "Additive", "L -> R", False),
        ("5", "<   <=   >   >=", "Relational", "L -> R", False),
        ("6", "==   !=", "Equality", "L -> R", False),
        ("7", "&&", "Logical AND", "L -> R", False),
        ("8", "||", "Logical OR", "L -> R", False),
        ("9", "? :", "Ternary Conditional", "R -> L", True),
        ("10", "=  +=  -=  *=  /=", "Assignment", "R -> L", True),
    ]
    # Vertical priority spine
    parts.append(_txt(52, 114, "HIGH", size=11, color=PAL["moss"], weight="700", anchor="middle", mono=True))
    parts.append(arrow(52, 122, 52, 486, color=PAL["moss"], marker="arr-moss", width=2.4))
    parts.append(_txt(52, 504, "LOW", size=11, color=PAL["clay"], weight="700", anchor="middle", mono=True))

    lx = 78
    for idx, (lvl, ops, cat, assoc, is_rtl) in enumerate(tiers):
        ry = 104 + idx * 40
        bg = PAL["clay_bg"] if is_rtl else (PAL["moss_bg"] if idx == 0 else PAL["card"])
        bd = PAL["clay"] if is_rtl else (PAL["moss"] if idx == 0 else PAL["border_strong"])
        ac = PAL["clay"] if is_rtl else PAL["slate"]
        parts.append(f'<rect x="{lx}" y="{ry}" width="556" height="34" rx="8" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>')
        parts.append(_pill(lx + 8, ry + 5, 34, 24, lvl, fill=PAL["rail"], stroke=PAL["border_strong"], color=PAL["ink"], size=11.5))
        parts.append(_txt(lx + 54, ry + 21, ops, size=12.5, color=PAL["ink"], weight="700", mono=True))
        parts.append(_txt(lx + 340, ry + 21, cat, size=11.5, color=PAL["ink2"]))
        parts.append(_pill(lx + 482, ry + 5, 64, 24, assoc, fill=PAL["card"], stroke=ac, color=ac, size=11))

    # Right sidebar: Worked Trace + Golden Rule
    rx, rw = 656, 268
    parts.append(_card(rx, 104, rw, 264, "Worked Evaluation Trace", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(_pill(rx + 14, 148, rw - 28, 28, "x = 2 + 3 * 4 > 10 && !0", fill="#23201E", stroke=PAL["ink"], color="#FAF8F3", size=11.5))
    steps = [
        ("Step 1 (Unary !)", "!0  =>  1", PAL["clay"]),
        ("Step 2 (Mult *)", "3 * 4  =>  12", PAL["ink"]),
        ("Step 3 (Add +)", "2 + 12  =>  14", PAL["ink"]),
        ("Step 4 (Rel >)", "14 > 10  =>  1", PAL["slate"]),
        ("Step 5 (AND &&)", "1 && 1  =>  1", PAL["moss"]),
        ("Step 6 (Assign =)", "x = 1  (Final)", PAL["moss"]),
    ]
    for i, (st, res, col) in enumerate(steps):
        sy = 198 + i * 27
        parts.append(_txt(rx + 16, sy, st, size=11.5, color=PAL["muted"], weight="600"))
        parts.append(_txt(rx + rw - 16, sy, res, size=11.5, color=col, weight="700", anchor="end", mono=True))

    # Golden rule card
    parts.append(_card(rx, 384, rw, 118, "Exam Memory Rule (R -> L)", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(_txt(rx + 14, 434, "Only 3 tiers group Right-to-Left:", size=12, color=PAL["ink"], weight="700"))
    parts.append(_txt(rx + 14, 456, "1. Unary  (++ -- ! ~ & *)", size=11.5, color=PAL["clay"], mono=True))
    parts.append(_txt(rx + 14, 474, "2. Ternary  (cond ? a : b)", size=11.5, color=PAL["clay"], mono=True))
    parts.append(_txt(rx + 14, 492, "3. Assignment  (a = b = 5)", size=11.5, color=PAL["clay"], mono=True))

    svg = wrap_svg(
        "C-1.6",
        "C Operator Precedence & Associativity Ladder",
        "Priority ranking from highest (Level 1) to lowest (Level 10) with R->L exceptions and worked trace",
        "\n  ".join(parts),
    )
    return _meta(
        "c-operator-precedence",
        "sub-c-u1",
        "C-1.6",
        "C Operator Precedence & Associativity Ladder",
        "Ten-level C operator precedence table highlighting Right-to-Left associativity tiers (Unary, Ternary, Assignment) and a step-by-step evaluation trace.",
        ["operators", "precedence", "associativity", "expressions", "unary", "ternary"],
        svg,
    )


# ---------------------------------------------------------------------------
# UNIT 2: Control Structures (Branching, Loops, Nested Loops, Break/Continue)
# ---------------------------------------------------------------------------

def _d07_unit2_map() -> dict:
    parts = []
    # Root box
    parts.append(rect_box(280, 102, 400, 52, "Unit 2: C Control Flow Architecture", "Altering sequential top-to-bottom execution", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=15))

    # Three branch lines
    cols = [178, 480, 782]
    parts.append(f'<line x1="480" y1="154" x2="480" y2="174" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(f'<line x1="{cols[0]}" y1="174" x2="{cols[2]}" y2="174" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    for cx in cols:
        parts.append(arrow(cx, 174, cx, 198, color=PAL["ink2"], marker="arr"))

    pillars = [
        (
            38,
            "1. Selection (Branching)",
            "Choose 1 path by condition",
            PAL["moss_bg"],
            PAL["moss"],
            PAL["moss_bd"],
            [
                ("if / if-else", "Binary True/False split"),
                ("else-if ladder", "Multi-range grading tests"),
                ("nested if", "Dependent sub-conditions"),
                ("switch-case", "O(1) integral/char dispatch"),
                ("ternary ?:", "Inline expression branch"),
            ],
        ),
        (
            340,
            "2. Iteration (Looping)",
            "Repeat block while true",
            PAL["slate_bg"],
            PAL["slate"],
            PAL["slate_bd"],
            [
                ("for loop", "Entry-ctrl; known count"),
                ("while loop", "Entry-ctrl; sentinel test"),
                ("do-while", "Exit-ctrl; runs >= 1 time"),
                ("nested loops", "2D grids, patterns, O(n^2)"),
                ("infinite loop", "for(;;) / while(1) + break"),
            ],
        ),
        (
            642,
            "3. Jump Statements",
            "Transfer control immediately",
            PAL["clay_bg"],
            PAL["clay"],
            PAL["clay_bd"],
            [
                ("break", "Exits innermost loop/switch"),
                ("continue", "Skips to next iteration"),
                ("return expr", "Exits function with value"),
                ("goto label", "Unstructured (avoid in exams)"),
                ("exit(code)", "Terminates entire process"),
            ],
        ),
    ]
    pw = 280
    for x, title, sub, bg, col, bd, items in pillars:
        parts.append(_card(x, 200, pw, 250, title, bg, col, bd))
        parts.append(_txt(x + 14, 250, sub, size=11.5, color=PAL["muted"], weight="600"))
        for idx, (k, v) in enumerate(items):
            ry = 278 + idx * 34
            parts.append(f'<rect x="{x+12}" y="{ry-16}" width="102" height="24" rx="6" fill="{bg}" stroke="{bd}"/>')
            parts.append(_txt(x + 63, ry, k, size=11, color=col, weight="700", anchor="middle", mono=True))
            parts.append(_txt(x + 122, ry, v, size=11, color=PAL["ink"]))

    # Bottom Theorem Bar
    parts.append(f'<rect x="38" y="466" width="884" height="44" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
    parts.append(_txt(480, 492, "Bohm-Jacopini Structured Program Theorem: Every computable algorithm needs only Sequence + Selection + Iteration.", size=12, color=PAL["ochre"], weight="700", anchor="middle"))

    svg = wrap_svg(
        "C-2.1",
        "Unit 2 Control Structures Architecture",
        "Taxonomy of C branching, entry/exit-controlled looping, and unconditional jump statements",
        "\n  ".join(parts),
    )
    return _meta(
        "c-unit2-map",
        "sub-c-u2",
        "C-2.1",
        "Unit 2 Control Structures Architecture",
        "Complete taxonomy of C control flow statements split into Selection (Branching), Iteration (Looping), and Unconditional Jumps.",
        ["unit2", "control-flow", "branching", "loops", "jumps"],
        svg,
    )


def _d08_ifelse_switch_flow() -> dict:
    parts = []
    # Left panel: if / else-if / else
    parts.append(_card(36, 102, 434, 408, "A. if / else-if / else Cascade (Sequential)", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    parts.append(oval(160, 158, 48, 16, "Entry", PAL["moss_bg"], PAL["moss"], PAL["moss"]))
    parts.append(arrow(160, 174, 160, 198, PAL["ink2"], "arr"))
    parts.append(diamond(160, 226, 62, 26, "m >= 75?"))
    parts.append(arrow(222, 226, 290, 226, PAL["moss"], "arr-moss", "True", 0, -6))
    parts.append(rect_box(294, 206, 152, 40, 'print("Dist")', fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=12, mono=True))

    parts.append(arrow(160, 252, 160, 286, PAL["clay"], "arr-clay", "False", -22, 4))
    parts.append(diamond(160, 314, 62, 26, "m >= 60?"))
    parts.append(arrow(222, 314, 290, 314, PAL["moss"], "arr-moss", "True", 0, -6))
    parts.append(rect_box(294, 294, 152, 40, 'print("First")', fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=12, mono=True))

    parts.append(arrow(160, 340, 160, 376, PAL["clay"], "arr-clay", "False", -22, 4))
    parts.append(rect_box(88, 378, 144, 38, 'else: "Pass"', fill=PAL["rail"], stroke=PAL["ink2"], title_size=12, mono=True))

    # Merge lines to Exit
    parts.append(_poly_arrow([(446, 226), (456, 226), (456, 444), (378, 444)], PAL["moss"], "arr-moss", width=1.6))
    parts.append(f'<line x1="446" y1="314" x2="456" y2="314" stroke="{PAL["moss"]}" stroke-width="1.6"/>')
    parts.append(arrow(232, 397, 290, 434, PAL["ink2"], "arr"))
    parts.append(oval(334, 444, 42, 16, "Next", PAL["rail"], PAL["ink2"], PAL["ink"]))
    parts.append(_pill(52, 474, 402, 26, "Supports ranges, floats, && / ||  |  Tests top-down", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=11))

    # Right panel: switch-case dispatch
    parts.append(_card(490, 102, 434, 408, "B. switch(expr) Jump Dispatch (Discrete)", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(rect_box(612, 148, 190, 42, "switch (grade)", "Evaluates int/char once", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=13, mono=True))

    # Dispatch hub lines
    parts.append(f'<line x1="707" y1="190" x2="707" y2="214" stroke="{PAL["slate"]}" stroke-width="2"/>')
    parts.append(f'<line x1="572" y1="214" x2="842" y2="214" stroke="{PAL["slate"]}" stroke-width="2"/>')
    cx_cases = [572, 707, 842]
    cases = [
        ("case 'A':", 'print("90+")', "break;", PAL["moss_bg"], PAL["moss"]),
        ("case 'B':", 'print("80+")', "break;", PAL["ochre_bg"], PAL["ochre"]),
        ("default:", 'print("Other")', "(exit)", PAL["rail"], PAL["ink2"]),
    ]
    for cx, (clbl, body, brk, bg, col) in zip(cx_cases, cases):
        parts.append(arrow(cx, 214, cx, 236, color=PAL["slate"], marker="arr-slate"))
        parts.append(f'<rect x="{cx-60}" y="238" width="120" height="106" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
        parts.append(_txt(cx, 260, clbl, size=12, color=col, weight="700", anchor="middle", mono=True))
        parts.append(f'<line x1="{cx-50}" y1="270" x2="{cx+50}" y2="270" stroke="{col}" stroke-opacity="0.35"/>')
        parts.append(_txt(cx, 294, body, size=11.5, color=PAL["ink"], anchor="middle", mono=True))
        parts.append(_pill(cx - 40, 310, 80, 22, brk, fill=PAL["card"], stroke=col, color=col, size=11))
        parts.append(arrow(cx, 344, cx, 376, color=col, marker="arr"))

    # Fall-through warning dashed arrow between case A and case B
    parts.append(_poly_arrow([(632, 294), (640, 294), (640, 278), (645, 278)], PAL["brick"], "arr-clay", width=1.8, dashed=True))

    # Merge bar to Next
    parts.append(f'<line x1="572" y1="378" x2="842" y2="378" stroke="{PAL["ink2"]}" stroke-width="1.8"/>')
    parts.append(arrow(707, 378, 707, 400, PAL["ink2"], "arr"))
    parts.append(oval(707, 418, 52, 16, "After switch", PAL["rail"], PAL["ink2"], PAL["ink"]))
    parts.append(_pill(506, 444, 402, 24, "Omitting break causes Fall-through into next case!", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11))
    parts.append(_pill(506, 474, 402, 26, "Int/char constants ONLY  |  O(1) jump table", fill=PAL["slate_bg"], stroke=PAL["slate_bd"], color=PAL["slate"], size=11))

    svg = wrap_svg(
        "C-2.2",
        "Decision Flow: if/else-if Cascade vs switch-case Dispatch",
        "Contrasting sequential boolean evaluation against constant-time integral jump dispatch and break semantics",
        "\n  ".join(parts),
    )
    return _meta(
        "c-ifelse-switch-flow",
        "sub-c-u2",
        "C-2.2",
        "Decision Flow: if/else-if Cascade vs switch-case Dispatch",
        "Side-by-side control flow comparison of if/else-if/else sequential diamonds and switch-case constant dispatch including break and fall-through behavior.",
        ["if-else", "switch-case", "branching", "break", "fall-through"],
        svg,
    )


def _d09_loops_comparison() -> dict:
    parts = []
    cols = [36, 339, 642]
    cw = 282

    # Column 1: for loop
    x = cols[0]
    cx = x + cw / 2
    parts.append(_card(x, 102, cw, 408, "1. for Loop (Entry-Controlled)", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    parts.append(rect_box(cx - 72, 148, 144, 34, "init: i = 0", fill=PAL["rail"], stroke=PAL["ink2"], title_size=12, mono=True))
    parts.append(arrow(cx, 182, cx, 206, PAL["ink2"], "arr"))
    parts.append(diamond(cx, 236, 62, 28, "i < n ?"))
    # False exit right
    parts.append(_poly_arrow([(cx + 62, 236), (x + cw - 18, 236), (x + cw - 18, 412), (cx + 46, 412)], PAL["clay"], "arr-clay", width=1.8))
    parts.append(_txt(cx + 84, 228, "False", size=11, color=PAL["clay"], weight="700", mono=True))
    # True down
    parts.append(arrow(cx, 264, cx, 290, PAL["moss"], "arr-moss", "True", -20, 4))
    parts.append(rect_box(cx - 66, 292, 132, 36, "Loop Body", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=12.5))
    parts.append(arrow(cx, 328, cx, 350, PAL["moss"], "arr-moss"))
    parts.append(rect_box(cx - 66, 352, 132, 32, "update: i++", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=12, mono=True))
    # Loop back left
    parts.append(_poly_arrow([(cx - 66, 368), (x + 18, 368), (x + 18, 236), (cx - 64, 236)], PAL["moss"], "arr-moss", width=1.8))
    parts.append(oval(cx, 412, 42, 15, "Exit", PAL["rail"], PAL["ink2"], PAL["ink"]))
    parts.append(_pill(x + 16, 444, cw - 32, 24, "Min Executions: 0 (Tests First)", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=11))
    parts.append(_txt(cx, 492, "Best for: Fixed / counter loops", size=11.5, color=PAL["ink2"], anchor="middle"))

    # Column 2: while loop
    x = cols[1]
    cx = x + cw / 2
    parts.append(_card(x, 102, cw, 408, "2. while Loop (Entry-Controlled)", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(rect_box(cx - 72, 148, 144, 34, "init before loop", fill=PAL["rail"], stroke=PAL["ink2"], title_size=11.5, mono=True))
    parts.append(arrow(cx, 182, cx, 206, PAL["ink2"], "arr"))
    parts.append(diamond(cx, 236, 62, 28, "cond ?"))
    parts.append(_poly_arrow([(cx + 62, 236), (x + cw - 18, 236), (x + cw - 18, 412), (cx + 46, 412)], PAL["clay"], "arr-clay", width=1.8))
    parts.append(_txt(cx + 84, 228, "False", size=11, color=PAL["clay"], weight="700", mono=True))
    parts.append(arrow(cx, 264, cx, 296, PAL["slate"], "arr-slate", "True", -20, 4))
    parts.append(rect_box(cx - 72, 298, 144, 64, "Loop Body\n+ Update var", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=12))
    parts.append(_poly_arrow([(cx - 72, 330), (x + 18, 330), (x + 18, 236), (cx - 64, 236)], PAL["slate"], "arr-slate", width=1.8))
    parts.append(oval(cx, 412, 42, 15, "Exit", PAL["rail"], PAL["ink2"], PAL["ink"]))
    parts.append(_pill(x + 16, 444, cw - 32, 24, "Min Executions: 0 (Tests First)", fill=PAL["slate_bg"], stroke=PAL["slate_bd"], color=PAL["slate"], size=11))
    parts.append(_txt(cx, 492, "Best for: Unknown / sentinel loops", size=11.5, color=PAL["ink2"], anchor="middle"))

    # Column 3: do-while loop
    x = cols[2]
    cx = x + cw / 2
    parts.append(_card(x, 102, cw, 408, "3. do-while (Exit-Controlled)", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(rect_box(cx - 72, 148, 144, 34, "init before loop", fill=PAL["rail"], stroke=PAL["ink2"], title_size=11.5, mono=True))
    parts.append(arrow(cx, 182, cx, 212, PAL["ink2"], "arr"))
    parts.append(rect_box(cx - 72, 214, 144, 58, "Loop Body\n(Runs FIRST!)", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=12))
    parts.append(arrow(cx, 272, cx, 302, PAL["clay"], "arr-clay"))
    parts.append(diamond(cx, 332, 62, 28, "cond ?"))
    # True loops back to Body
    parts.append(_poly_arrow([(cx - 62, 332), (x + 18, 332), (x + 18, 242), (cx - 74, 242)], PAL["moss"], "arr-moss", width=1.8))
    parts.append(_txt(x + 42, 322, "True", size=11, color=PAL["moss"], weight="700", mono=True))
    # False goes down to Exit
    parts.append(arrow(cx, 360, cx, 394, PAL["clay"], "arr-clay", "False", 24, 3))
    parts.append(oval(cx, 412, 42, 15, "Exit", PAL["rail"], PAL["ink2"], PAL["ink"]))
    parts.append(_pill(x + 16, 444, cw - 32, 24, "Min Executions: 1 (Tests Last!)", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))
    parts.append(_txt(cx, 492, "Note: Ends with semicolon  while(c);", size=11, color=PAL["clay"], anchor="middle", mono=True))

    svg = wrap_svg(
        "C-2.3",
        "Entry-Controlled (for, while) vs Exit-Controlled (do-while)",
        "Flowchart execution order proving minimum 0 iterations for entry-controlled loops vs 1 for do-while",
        "\n  ".join(parts),
    )
    return _meta(
        "c-loops-comparison",
        "sub-c-u2",
        "C-2.3",
        "Entry-Controlled (for, while) vs Exit-Controlled (do-while)",
        "Three-column flowchart comparison of for, while, and do-while loops highlighting condition placement, minimum iteration counts (0 vs 1), and ideal use cases.",
        ["loops", "for", "while", "do-while", "entry-controlled", "exit-controlled"],
        svg,
    )


def _d10_nested_loop_matrix() -> dict:
    parts = []
    # Left panel: Code + Iteration formula
    parts.append(_card(36, 102, 294, 408, "Nested Loop Source Code", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(f'<rect x="50" y="148" width="266" height="170" rx="10" fill="#23201E" stroke="{PAL["ink"]}"/>')
    code = [
        ("for (int i = 1; i <= 4; i++) {", "#9AD1A8"),
        ("  for (int j = 1; j <= i; j++) {", "#F5D08A"),
        ('    printf("* ");', "#F3B59B"),
        ("  }", "#F5D08A"),
        ('  printf("\\n");', "#9BC4E2"),
        ("}", "#9AD1A8"),
    ]
    for idx, (ln, col) in enumerate(code):
        parts.append(_txt(62, 176 + idx * 24, ln, size=11.5, color=col, mono=True))

    parts.append(_pill(50, 336, 126, 24, "Outer: i (Rows)", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=11))
    parts.append(_pill(186, 336, 130, 24, "Inner: j (Cols)", fill=PAL["ochre_bg"], stroke=PAL["ochre_bd"], color=PAL["ochre"], size=11))
    parts.append(f'<rect x="50" y="374" width="266" height="120" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>')
    parts.append(_txt(64, 398, "Execution Count Trace", size=12.5, color=PAL["ink"], weight="700"))
    parts.append(_txt(64, 422, "Outer loop runs:  N = 4 times", size=11.5, color=PAL["moss"], mono=True))
    parts.append(_txt(64, 444, "Inner runs: 1 + 2 + 3 + 4 = 10", size=11.5, color=PAL["ochre"], mono=True))
    parts.append(_txt(64, 466, "Formula: N*(N+1)/2  =>  O(N^2)", size=11.5, color=PAL["clay"], weight="700", mono=True))
    parts.append(_txt(64, 484, "Inner resets j=1 on EVERY new i", size=11, color=PAL["muted"]))

    # Center panel: 4x4 (i, j) Matrix
    parts.append(_card(348, 102, 344, 408, "Coordinate Trace Table: (i, j) where j <= i", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    gx, gy = 404, 184
    cell_w, cell_h = 68, 66
    # Column headers j=1..4
    parts.append(_txt(gx + 2 * cell_w, 152, "Inner Loop Column (j)", size=11.5, color=PAL["ochre"], weight="700", anchor="middle"))
    for j in range(1, 5):
        parts.append(_txt(gx + (j - 0.5) * cell_w, 174, f"j={j}", size=12, color=PAL["ochre"], weight="700", anchor="middle", mono=True))
    # Row headers i=1..4 + cells
    for i in range(1, 5):
        ry = gy + (i - 1) * cell_h
        parts.append(_txt(gx - 22, ry + cell_h / 2 + 4, f"i={i}", size=12, color=PAL["moss"], weight="700", anchor="middle", mono=True))
        for j in range(1, 5):
            cx = gx + (j - 1) * cell_w
            active = j <= i
            fill = PAL["moss_bg"] if active else PAL["bg"]
            st = PAL["moss"] if active else PAL["border"]
            parts.append(f'<rect x="{cx+2}" y="{ry+2}" width="{cell_w-4}" height="{cell_h-4}" rx="8" fill="{fill}" stroke="{st}" stroke-width="1.4"/>')
            if active:
                parts.append(_txt(cx + cell_w / 2, ry + 26, f"({i},{j})", size=11.5, color=PAL["moss"], weight="700", anchor="middle", mono=True))
                parts.append(_txt(cx + cell_w / 2, ry + 50, "*", size=18, color=PAL["clay"], weight="700", anchor="middle", mono=True))
            else:
                parts.append(_txt(cx + cell_w / 2, ry + 30, f"({i},{j})", size=11, color=PAL["muted"], anchor="middle", mono=True))
                parts.append(_txt(cx + cell_w / 2, ry + 48, "skip", size=11, color=PAL["muted"], anchor="middle", mono=True))
    parts.append(_txt(520, 484, "Green cells satisfy j <= i and print '* '", size=11.5, color=PAL["moss"], weight="700", anchor="middle"))

    # Right panel: Terminal Output
    parts.append(_card(710, 102, 214, 408, "Console Output", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(f'<rect x="726" y="148" width="182" height="196" rx="10" fill="#23201E" stroke="{PAL["ink"]}"/>')
    parts.append(_txt(740, 172, "$ ./pattern", size=11.5, color="#9AD1A8", mono=True))
    star_rows = ["*", "* *", "* * *", "* * * *"]
    for idx, sr in enumerate(star_rows):
        parts.append(_txt(744, 208 + idx * 32, sr, size=16, color="#F5D08A", weight="700", mono=True))
        parts.append(_txt(894, 206 + idx * 32, f"i={idx+1}", size=11, color="#A8A29E", anchor="end", mono=True))

    parts.append(_txt(817, 372, "Row-by-Row Summary", size=12, color=PAL["ink"], weight="700", anchor="middle"))
    for idx in range(1, 5):
        parts.append(_txt(736, 398 + (idx - 1) * 24, f"i={idx} -> j: 1..{idx} ({idx} star{'s' if idx>1 else ''})", size=11.5, color=PAL["ink2"], mono=True))

    svg = wrap_svg(
        "C-2.4",
        "Nested Loop Trace: Outer (i) x Inner (j) Star Triangle",
        "Visualizing how each outer row resets the inner column counter to generate 2D patterns",
        "\n  ".join(parts),
    )
    return _meta(
        "c-nested-loop-matrix",
        "sub-c-u2",
        "C-2.4",
        "Nested Loop Trace: Outer (i) x Inner (j) Star Triangle",
        "Step-by-step coordinate matrix tracing nested for(i) and for(j) loops for a right-triangle star pattern with total O(N^2) iteration count.",
        ["nested-loops", "patterns", "matrix", "trace", "for-loop"],
        svg,
    )


def _d11_break_continue_flow() -> dict:
    parts = []
    # Left panel: break
    parts.append(_card(36, 102, 434, 408, "A. break — Exits Loop Immediately", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(f'<rect x="52" y="144" width="402" height="58" rx="8" fill="#23201E"/>')
    parts.append(_txt(64, 166, "for (int i=1; i<=5; i++) {", size=11.5, color="#FAF8F3", mono=True))
    parts.append(_txt(64, 188, '  if (i == 3) break;   printf("%d ", i); }', size=11.5, color="#F3B59B", mono=True))

    cx = 200
    parts.append(diamond(cx, 240, 56, 22, "i <= 5?"))
    parts.append(arrow(cx, 262, cx, 286, PAL["moss"], "arr-moss", "T", -12, 4))
    parts.append(diamond(cx, 312, 56, 22, "i == 3?"))
    # True -> BREAK jump straight to Exit
    parts.append(_poly_arrow([(cx + 56, 312), (438, 312), (438, 430), (382, 430)], PAL["brick"], "arr-clay", width=2.5))
    parts.append(_pill(274, 282, 146, 24, "break -> EXIT LOOP", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11))
    # False -> printf -> i++
    parts.append(arrow(cx, 334, cx, 360, PAL["ink2"], "arr", "F", -12, 4))
    parts.append(rect_box(cx - 64, 362, 128, 32, 'printf("%d", i)', fill=PAL["card"], stroke=PAL["ink2"], title_size=11.5, mono=True))
    parts.append(arrow(cx, 394, cx, 414, PAL["ink2"], "arr"))
    parts.append(rect_box(cx - 48, 416, 96, 28, "i++", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=12, mono=True))
    # Loop back left
    parts.append(_poly_arrow([(cx - 48, 430), (62, 430), (62, 240), (cx - 58, 240)], PAL["moss"], "arr-moss", width=1.8))
    # Exit pill
    parts.append(oval(334, 430, 46, 16, "After Loop", PAL["clay_bg"], PAL["clay"], PAL["clay"]))
    parts.append(_pill(52, 468, 402, 28, "Output: 1 2   (Iterations 3, 4, 5 aborted)", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=12))

    # Right panel: continue
    parts.append(_card(490, 102, 434, 408, "B. continue — Jumps to Update / Next Iter", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(f'<rect x="506" y="144" width="402" height="58" rx="8" fill="#23201E"/>')
    parts.append(_txt(518, 166, "for (int i=1; i<=5; i++) {", size=11.5, color="#FAF8F3", mono=True))
    parts.append(_txt(518, 188, '  if (i == 3) continue;  printf("%d ", i); }', size=11.5, color="#9BC4E2", mono=True))

    cx2 = 640
    parts.append(diamond(cx2, 240, 56, 22, "i <= 5?"))
    # False exit right cleanly into top of Exit oval at (876, 430)
    parts.append(_poly_arrow([(cx2 + 56, 240), (876, 240), (876, 412)], PAL["ink2"], "arr", width=1.6))
    parts.append(_txt(786, 232, "False (Exit)", size=11, color=PAL["muted"], anchor="middle", mono=True))
    parts.append(arrow(cx2, 262, cx2, 286, PAL["moss"], "arr-moss", "T", -12, 4))
    parts.append(diamond(cx2, 312, 56, 22, "i == 3?"))
    # True -> CONTINUE skips printf, drops down at x=778 into right side of i++!
    parts.append(_poly_arrow([(cx2 + 56, 312), (778, 312), (778, 430), (cx2 + 50, 430)], PAL["slate"], "arr-slate", width=2.5))
    parts.append(_pill(704, 280, 160, 24, "continue -> jump i++", fill=PAL["slate_bg"], stroke=PAL["slate"], color=PAL["slate"], size=11))
    # False -> printf -> i++
    parts.append(arrow(cx2, 334, cx2, 360, PAL["ink2"], "arr", "F", -12, 4))
    parts.append(rect_box(cx2 - 64, 362, 128, 32, 'printf("%d", i)', fill=PAL["card"], stroke=PAL["ink2"], title_size=11.5, mono=True))
    parts.append(arrow(cx2, 394, cx2, 414, PAL["ink2"], "arr"))
    parts.append(rect_box(cx2 - 48, 416, 96, 28, "i++", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=12, mono=True))
    # Loop back left
    parts.append(_poly_arrow([(cx2 - 48, 430), (516, 430), (516, 240), (cx2 - 58, 240)], PAL["moss"], "arr-moss", width=1.8))
    parts.append(oval(876, 430, 32, 15, "Exit", PAL["rail"], PAL["ink2"], PAL["ink"]))
    parts.append(_pill(506, 468, 402, 28, "Output: 1 2 4 5   (Only i == 3 skipped)", fill=PAL["slate_bg"], stroke=PAL["slate"], color=PAL["slate"], size=12))

    svg = wrap_svg(
        "C-2.5",
        "Jump Control Targets: break vs continue Inside a Loop",
        "Exact control-transfer arrows contrasting loop termination (break) against single-iteration skipping (continue)",
        "\n  ".join(parts),
    )
    return _meta(
        "c-break-continue-flow",
        "sub-c-u2",
        "C-2.5",
        "Jump Control Targets: break vs continue Inside a Loop",
        "Side-by-side flowcharts showing exact jump destinations for break (exits entire loop) versus continue (skips body remainder and jumps to update/condition).",
        ["break", "continue", "jumps", "loops", "control-flow"],
        svg,
    )


# ---------------------------------------------------------------------------
# UNIT 3: Functions, Call Stack, Recursion & Storage Classes
# ---------------------------------------------------------------------------

def _d12_unit3_map() -> dict:
    parts = []
    parts.append(rect_box(240, 102, 480, 50, "Unit 3: Modularity, Functions & Memory Lifetimes", "Decomposing programs into reusable stack-framed routines", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=14.5))

    xs = [36, 262, 488, 714]
    pw = 210
    parts.append(f'<line x1="480" y1="152" x2="480" y2="170" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(f'<line x1="{xs[0]+pw/2}" y1="170" x2="{xs[3]+pw/2}" y2="170" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    for x in xs:
        parts.append(arrow(x + pw / 2, 170, x + pw / 2, 192, PAL["ink2"], "arr"))

    pillars = [
        (
            xs[0],
            "1. Function Anatomy",
            PAL["moss_bg"],
            PAL["moss"],
            PAL["moss_bd"],
            ["Prototype (Declaration)", "Definition (Body)", "Function Call site", "Return type / void", "Library vs User-def"],
            "int add(int, int);",
        ),
        (
            xs[1],
            "2. Parameter Passing",
            PAL["slate_bg"],
            PAL["slate"],
            PAL["slate_bd"],
            ["Actual vs Formal args", "Call by Value (copy)", "Caller vars untouched", "Call by Ref (pointers)", "Arrays decay to ptr"],
            "swap(&a, &b);",
        ),
        (
            xs[2],
            "3. Recursion & Stack",
            PAL["ochre_bg"],
            PAL["ochre"],
            PAL["ochre_bd"],
            ["Base case (stops)", "Recursive subproblem", "LIFO Call Stack push", "Unwind & return val", "Stack Overflow risk"],
            "return n*fact(n-1);",
        ),
        (
            xs[3],
            "4. Storage Classes",
            PAL["clay_bg"],
            PAL["clay"],
            PAL["clay_bd"],
            ["auto: local stack", "static: persistent 0", "extern: cross-file", "register: CPU hint", "Scope vs Lifetime"],
            "static int count;",
        ),
    ]
    for x, title, bg, col, bd, items, code_tag in pillars:
        parts.append(_card(x, 194, pw, 246, title, bg, col, bd))
        for i, it in enumerate(items):
            parts.append(f'<circle cx="{x+16}" cy="{244 + i*31}" r="3" fill="{col}"/>')
            parts.append(_txt(x + 26, 248 + i * 31, it, size=11.5, color=PAL["ink"]))
        parts.append(_pill(x + 12, 404, pw - 24, 24, code_tag, fill=PAL["rail"], stroke=bd, color=col, size=11))

    # Bottom Memory Segment Overview Strip
    parts.append(f'<rect x="36" y="456" width="888" height="54" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>')
    parts.append(_txt(52, 488, "C Process RAM:", size=12, color=PAL["ink"], weight="700"))
    segs = [
        ("Code / Text", PAL["slate_bg"], PAL["slate"]),
        ("Global / static (Data/BSS)", PAL["ochre_bg"], PAL["ochre"]),
        ("Heap (malloc)", PAL["moss_bg"], PAL["moss"]),
        ("Call Stack (auto frames)", PAL["clay_bg"], PAL["clay"]),
    ]
    sx = 166
    for lbl, bg, col in segs:
        sw = 180
        parts.append(f'<rect x="{sx}" y="468" width="{sw}" height="30" rx="6" fill="{bg}" stroke="{col}" stroke-width="1.3"/>')
        parts.append(_txt(sx + sw / 2, 487, lbl, size=11, color=col, weight="700", anchor="middle", mono=True))
        sx += sw + 10

    svg = wrap_svg(
        "C-3.1",
        "Unit 3 Functions, Recursion & Storage Architecture",
        "How C organizes reusable subroutines, parameter passing, stack frames, and variable lifetimes",
        "\n  ".join(parts),
    )
    return _meta(
        "c-unit3-map",
        "sub-c-u3",
        "C-3.1",
        "Unit 3 Functions, Recursion & Storage Architecture",
        "Unit 3 conceptual map uniting function prototypes, call-by-value/reference, recursion, storage classes, and C process RAM segments.",
        ["unit3", "functions", "recursion", "storage-classes", "call-stack"],
        svg,
    )


def _d13_call_stack_frames() -> dict:
    parts = []
    # Left: C Program Trace
    parts.append(_card(36, 102, 276, 408, "1. Caller & Callee Code", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    parts.append(f'<rect x="48" y="146" width="252" height="236" rx="10" fill="#23201E"/>')
    lines = [
        ("1", "int add(int x, int y) {", "#9BC4E2"),
        ("2", "  int s = x + y;", "#F5D08A"),
        ("3", "  return s;", "#9AD1A8"),
        ("4", "}", "#9BC4E2"),
        ("5", "int main(void) {", "#F3B59B"),
        ("6", "  int a = 5, b = 7;", "#FAF8F3"),
        ("7", "  int r = add(a, b);", "#F5D08A"),
        ("8", '  printf("%d", r);', "#FAF8F3"),
        ("9", "}", "#F3B59B"),
    ]
    for i, (ln, txt, col) in enumerate(lines):
        ly = 172 + i * 24
        parts.append(_txt(58, ly, ln, size=11, color="#78716C", mono=True))
        parts.append(_txt(74, ly, txt, size=11.5, color=col, mono=True))
    parts.append(_pill(48, 398, 252, 28, "Call pushes frame (LIFO)", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))
    parts.append(_pill(48, 434, 252, 28, "return pops frame & restores", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))
    parts.append(_txt(174, 488, "Args a=5, b=7 copied into x, y", size=11.5, color=PAL["muted"], anchor="middle"))

    # Center: RAM Call Stack Visual
    parts.append(_card(334, 102, 342, 408, "2. RAM Call Stack (Active at Line 2)", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(_txt(505, 152, "Low Addr (Stack grows upward visually / LIFO)", size=11, color=PAL["muted"], anchor="middle", mono=True))

    # Stack Pointer SP
    parts.append(_pill(346, 174, 56, 26, "SP ->", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11.5))

    # Active Frame: add(x, y)
    fx, fw = 410, 248
    parts.append(f'<rect x="{fx}" y="168" width="{fw}" height="148" rx="10" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="2"/>')
    parts.append(_txt(fx + 12, 190, "Frame #2: add(x, y)  [ACTIVE]", size=12, color=PAL["clay"], weight="700", mono=True))
    add_rows = [
        ("Local var s", "12", "0x7F10"),
        ("Param y (copy)", "7", "0x7F14"),
        ("Param x (copy)", "5", "0x7F18"),
        ("Return Addr", "main:L7", "0x7F1C"),
    ]
    for i, (k, v, addr) in enumerate(add_rows):
        ry = 200 + i * 27
        parts.append(f'<rect x="{fx+10}" y="{ry}" width="{fw-20}" height="23" rx="4" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}"/>')
        parts.append(_txt(fx + 18, ry + 15.5, k, size=11, color=PAL["ink"], mono=True))
        parts.append(_txt(fx + 162, ry + 15.5, v, size=11, color=PAL["clay"], weight="700", anchor="middle", mono=True))
        parts.append(_txt(fx + fw - 16, ry + 15.5, addr, size=11, color=PAL["muted"], anchor="end", mono=True))

    # Base Frame: main()
    parts.append(f'<rect x="{fx}" y="330" width="{fw}" height="148" rx="10" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(_txt(fx + 12, 352, "Frame #1: main()  [PAUSED]", size=12, color=PAL["moss"], weight="700", mono=True))
    main_rows = [
        ("Local var r", "<- 12", "0x7F24"),
        ("Local var b", "7", "0x7F28"),
        ("Local var a", "5", "0x7F2C"),
        ("Return Addr", "OS crt0", "0x7F30"),
    ]
    for i, (k, v, addr) in enumerate(main_rows):
        ry = 362 + i * 27
        parts.append(f'<rect x="{fx+10}" y="{ry}" width="{fw-20}" height="23" rx="4" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}"/>')
        parts.append(_txt(fx + 18, ry + 15.5, k, size=11, color=PAL["ink"], mono=True))
        parts.append(_txt(fx + 162, ry + 15.5, v, size=11, color=PAL["moss"], weight="700", anchor="middle", mono=True))
        parts.append(_txt(fx + fw - 16, ry + 15.5, addr, size=11, color=PAL["muted"], anchor="end", mono=True))

    parts.append(_txt(505, 498, "High Addr (0x7FFF) — Base of Stack", size=11, color=PAL["muted"], anchor="middle", mono=True))

    # Right: Push / Pop Lifecycle Steps
    parts.append(_card(696, 102, 228, 408, "3. Push / Pop Lifecycle", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    steps = [
        ("1. PUSH on Call", "main() saves Ret Addr (L7)", "and pushes x=5, y=7.", PAL["clay_bg"], PAL["clay"]),
        ("2. EXECUTE", "SP advances; add() computes", "local variable s = 12.", PAL["ochre_bg"], PAL["ochre"]),
        ("3. RETURN Value", "Result 12 placed in CPU", "return register (EAX/RAX).", PAL["slate_bg"], PAL["slate"]),
        ("4. POP on Return", "add() frame freed; SP resets", "to main() & assigns r = 12.", PAL["moss_bg"], PAL["moss"]),
    ]
    for i, (st, l1, l2, bg, col) in enumerate(steps):
        sy = 148 + i * 86
        parts.append(f'<rect x="708" y="{sy}" width="204" height="74" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.3"/>')
        parts.append(_txt(720, sy + 22, st, size=12, color=col, weight="700"))
        parts.append(_txt(720, sy + 43, l1, size=11, color=PAL["ink"]))
        parts.append(_txt(720, sy + 60, l2, size=11, color=PAL["ink"]))

    svg = wrap_svg(
        "C-3.2",
        "RAM Call Stack Frames: Push, Execute & Pop Lifecycle",
        "How C allocates local variables, parameters, return addresses, and moves the Stack Pointer (SP)",
        "\n  ".join(parts),
    )
    return _meta(
        "c-call-stack-frames",
        "sub-c-u3",
        "C-3.2",
        "RAM Call Stack Frames: Push, Execute & Pop Lifecycle",
        "Runtime visualization of C stack frames during main() calling add(5,7), illustrating local storage, return addresses, Stack Pointer movement, and LIFO cleanup.",
        ["call-stack", "stack-frame", "functions", "memory", "stack-pointer", "lifo"],
        svg,
    )


def _d14_recursion_tree() -> dict:
    parts = []
    # Left Panel: fact(4) linear unwinding stack
    parts.append(_card(36, 102, 376, 408, "A. Linear Recursion: fact(4) Unwinding", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    f_nodes = [
        ("fact(4)", "4 * fact(3)", "ret 24", PAL["moss_bg"], PAL["moss"]),
        ("fact(3)", "3 * fact(2)", "ret 6", PAL["card"], PAL["ink2"]),
        ("fact(2)", "2 * fact(1)", "ret 2", PAL["card"], PAL["ink2"]),
        ("fact(1)", "1 * fact(0)", "ret 1", PAL["card"], PAL["ink2"]),
        ("fact(0)", "BASE CASE = 1", "ret 1", PAL["ochre_bg"], PAL["ochre"]),
    ]
    for i, (call, expr, ret, bg, col) in enumerate(f_nodes):
        ry = 148 + i * 64
        parts.append(f'<rect x="62" y="{ry}" width="196" height="44" rx="9" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
        parts.append(_txt(76, ry + 19, call, size=12, color=col, weight="700", mono=True))
        parts.append(_txt(76, ry + 36, expr, size=11, color=PAL["ink2"], mono=True))
        # Return badge on right
        parts.append(_pill(290, ry + 10, 96, 24, ret, fill=PAL["clay_bg"] if i == 0 else PAL["rail"], stroke=PAL["clay"] if i == 0 else PAL["border_strong"], color=PAL["clay"] if i == 0 else PAL["ink"], size=11.5))
        if i < 4:
            # Downward call arrow
            parts.append(arrow(120, ry + 44, 120, ry + 62, PAL["moss"], "arr-moss", width=1.8))
            # Upward return arrow
            parts.append(arrow(338, ry + 72, 338, ry + 36, PAL["clay"], "arr-clay", width=1.8))
    parts.append(_txt(120, 480, "Calls push (depth 5)", size=11, color=PAL["moss"], weight="700", anchor="middle"))
    parts.append(_txt(338, 480, "Returns unwind", size=11, color=PAL["clay"], weight="700", anchor="middle"))
    parts.append(_txt(224, 500, "Time: O(n)  |  Stack Space: O(n)", size=11.5, color=PAL["ink2"], anchor="middle", mono=True))

    # Right Panel: fib(4) binary call tree
    parts.append(_card(430, 102, 494, 408, "B. Tree Recursion: fib(4) Call Tree (9 Calls)", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))

    # Coordinates for fib(4) tree nodes
    nodes = {
        "r": (678, 174, "fib(4)", "3", PAL["slate_bg"], PAL["slate"]),
        "l": (566, 250, "fib(3)", "2", PAL["card"], PAL["ink2"]),
        "rr": (792, 250, "fib(2)", "1", PAL["clay_bg"], PAL["clay"]),
        "ll": (502, 330, "fib(2)", "1", PAL["clay_bg"], PAL["clay"]),
        "lr": (628, 330, "fib(1)", "1", PAL["moss_bg"], PAL["moss"]),
        "rl": (744, 330, "fib(1)", "1", PAL["moss_bg"], PAL["moss"]),
        "rrr": (848, 330, "fib(0)", "0", PAL["moss_bg"], PAL["moss"]),
        "lll": (466, 412, "fib(1)", "1", PAL["moss_bg"], PAL["moss"]),
        "llr": (544, 412, "fib(0)", "0", PAL["moss_bg"], PAL["moss"]),
    }
    edges = [
        ("r", "l"), ("r", "rr"),
        ("l", "ll"), ("l", "lr"),
        ("rr", "rl"), ("rr", "rrr"),
        ("ll", "lll"), ("ll", "llr"),
    ]
    for p, c in edges:
        x1, y1 = nodes[p][0], nodes[p][1] + 18
        x2, y2 = nodes[c][0], nodes[c][1] - 20
        parts.append(arrow(x1, y1, x2, y2, PAL["ink2"], "arr", width=1.6))

    for key, (nx, ny, lbl, val, bg, col) in nodes.items():
        parts.append(f'<rect x="{nx-38}" y="{ny-18}" width="76" height="36" rx="18" fill="{bg}" stroke="{col}" stroke-width="1.7"/>')
        parts.append(_txt(nx, ny + 4, lbl, size=11.5, color=col, weight="700", anchor="middle", mono=True))
        # Tiny return value pill on top-right
        parts.append(f'<circle cx="{nx+34}" cy="{ny-14}" r="11" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.3"/>')
        parts.append(_txt(nx + 34, ny - 10, val, size=11, color=col, weight="700", anchor="middle", mono=True))

    # Legend / insight pills at bottom of right card
    parts.append(_pill(448, 456, 152, 24, "Green = Base Case", fill=PAL["moss_bg"], stroke=PAL["moss_bd"], color=PAL["moss"], size=11))
    parts.append(_pill(612, 456, 294, 24, "Clay = Duplicate fib(2) -> O(2^n)!", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))
    parts.append(_txt(677, 500, "Missing base case causes Infinite Recursion -> Stack Overflow", size=11.5, color=PAL["brick"], weight="700", anchor="middle"))

    svg = wrap_svg(
        "C-3.3",
        "Recursion Visualized: Linear Unwinding vs Call Tree",
        "Comparing stack unwinding in factorial fact(4) against overlapping recursive calls in fib(4)",
        "\n  ".join(parts),
    )
    return _meta(
        "c-recursion-tree",
        "sub-c-u3",
        "C-3.3",
        "Recursion Visualized: Linear Unwinding vs Call Tree",
        "Dual visualization of linear recursion via fact(4) stack push/unwind and tree recursion via fib(4) showing base cases and exponential O(2^n) recomputation.",
        ["recursion", "factorial", "fibonacci", "call-tree", "base-case"],
        svg,
    )


def _d15_storage_classes() -> dict:
    parts = []
    quads = [
        (
            36,
            102,
            "1. auto  (Default Local)",
            PAL["moss_bg"],
            PAL["moss"],
            PAL["moss_bd"],
            [
                ("Storage:", "RAM (Call Stack)"),
                ("Default Val:", "Garbage (uninitialized)"),
                ("Scope:", "Local to enclosing block { }"),
                ("Lifetime:", "Created on entry, freed on exit"),
            ],
            "auto int x = 10;  // 'auto' optional",
        ),
        (
            490,
            102,
            "2. static  (Persistent)",
            PAL["slate_bg"],
            PAL["slate"],
            PAL["slate_bd"],
            [
                ("Storage:", "RAM (Data / BSS Segment)"),
                ("Default Val:", "Zero (0) — initialized once!"),
                ("Scope:", "Local block (or file if global)"),
                ("Lifetime:", "Entire program execution"),
            ],
            "static int calls = 0;  calls++;",
        ),
        (
            36,
            290,
            "3. extern  (Global Link)",
            PAL["ochre_bg"],
            PAL["ochre"],
            PAL["ochre_bd"],
            [
                ("Storage:", "RAM (Global Data Segment)"),
                ("Default Val:", "Zero (0)"),
                ("Scope:", "Global across multiple .c files"),
                ("Lifetime:", "Entire program execution"),
            ],
            "extern int shared_total;  // no alloc",
        ),
        (
            490,
            290,
            "4. register  (Fast Access)",
            PAL["clay_bg"],
            PAL["clay"],
            PAL["clay_bd"],
            [
                ("Storage:", "CPU Register (compiler hint)"),
                ("Default Val:", "Garbage (uninitialized)"),
                ("Scope:", "Local to enclosing block { }"),
                ("Lifetime:", "Till control exits block"),
            ],
            "register int i;  // Error: &i illegal!",
        ),
    ]
    qw, qh = 434, 174
    for x, y, title, bg, col, bd, specs, ex in quads:
        parts.append(_card(x, y, qw, qh, title, bg, col, bd))
        for i, (k, v) in enumerate(specs):
            ry = y + 54 + i * 22
            parts.append(_txt(x + 16, ry, k, size=11.5, color=col, weight="700", mono=True))
            parts.append(_txt(x + 114, ry, v, size=11.5, color=PAL["ink"]))
        parts.append(_pill(x + 14, y + 138, qw - 28, 25, ex, fill=PAL["rail"], stroke=bd, color=col, size=11))

    # Bottom takeaway strip
    parts.append(f'<rect x="36" y="476" width="888" height="34" rx="8" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>')
    parts.append(_txt(480, 497, "Quick Exam Rule: auto & register = Garbage + Block Lifetime  |  static & extern = Zero-Init + Program Lifetime", size=12, color=PAL["ink"], weight="700", anchor="middle"))

    svg = wrap_svg(
        "C-3.4",
        "C Storage Classes: 4-Quadrant Comparison Matrix",
        "Contrasting auto, static, extern, and register across Storage, Default Value, Scope, and Lifetime",
        "\n  ".join(parts),
    )
    return _meta(
        "c-storage-classes",
        "sub-c-u3",
        "C-3.4",
        "C Storage Classes: 4-Quadrant Comparison Matrix",
        "Four-quadrant matrix comparing auto, static, extern, and register storage classes by memory location, default value, visibility scope, and lifetime.",
        ["storage-classes", "auto", "static", "extern", "register", "scope", "lifetime"],
        svg,
    )


# ---------------------------------------------------------------------------
# UNIT 4: Arrays, Memory Addressing, Search, Sort, Decay & Struct/Union Bridge
# ---------------------------------------------------------------------------

def _d16_unit4_map() -> dict:
    parts = []
    parts.append(rect_box(224, 102, 512, 50, "Unit 4: Arrays, Contiguous Memory & Core Algorithms", "Homogeneous indexed collections, memory formulas, searching, and sorting", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=14.5))

    xs = [36, 262, 488, 714]
    pw = 210
    parts.append(f'<line x1="480" y1="152" x2="480" y2="170" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(f'<line x1="{xs[0]+pw/2}" y1="170" x2="{xs[3]+pw/2}" y2="170" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    for x in xs:
        parts.append(arrow(x + pw / 2, 170, x + pw / 2, 192, PAL["ink2"], "arr"))

    pillars = [
        (
            xs[0],
            "1. 1D Arrays",
            PAL["moss_bg"],
            PAL["moss"],
            PAL["moss_bd"],
            ["Contiguous RAM block", "Zero-based: 0 .. n-1", "O(1) direct indexing", "Addr = Base + i*size", "Fixed size at compile"],
            "int a[5] = {1,2,3};",
        ),
        (
            xs[1],
            "2. 2D Matrices",
            PAL["slate_bg"],
            PAL["slate"],
            PAL["slate_bd"],
            ["Grid m[Rows][Cols]", "Row-Major flat RAM", "Base + (i*C+j)*size", "Nested i/j traversal", "Add, Multiply, Transp"],
            "int m[3][3];",
        ),
        (
            xs[2],
            "3. Array -> Function",
            PAL["ochre_bg"],
            PAL["ochre"],
            PAL["ochre_bd"],
            ["Decays to base ptr", "Passes &a[0] address", "In-place mutation!", "Must pass length n", "sizeof(arr) == ptr"],
            "void f(int a[], int n)",
        ),
        (
            xs[3],
            "4. Search & Sort",
            PAL["clay_bg"],
            PAL["clay"],
            PAL["clay_bd"],
            ["Linear Search: O(n)", "Binary Search: O(lgn)", "Bubble Sort: O(n^2)", "Selection Sort: O(n^2)", "Sem-II: struct/union"],
            "if (a[j] > a[j+1])",
        ),
    ]
    for x, title, bg, col, bd, items, tag in pillars:
        parts.append(_card(x, 194, pw, 246, title, bg, col, bd))
        for i, it in enumerate(items):
            parts.append(f'<circle cx="{x+16}" cy="{244 + i*31}" r="3" fill="{col}"/>')
            parts.append(_txt(x + 26, 248 + i * 31, it, size=11.5, color=PAL["ink"]))
        parts.append(_pill(x + 12, 404, pw - 24, 24, tag, fill=PAL["rail"], stroke=bd, color=col, size=11))

    # Bottom caution bar
    parts.append(f'<rect x="36" y="456" width="888" height="54" rx="10" fill="{PAL["brick_bg"]}" stroke="{PAL["brick"]}" stroke-width="1.3"/>')
    parts.append(_txt(480, 479, "Three Golden Rules of C Arrays", size=12.5, color=PAL["brick"], weight="700", anchor="middle"))
    parts.append(_txt(480, 499, "1. All elements share ONE data type   •   2. Valid indices are ALWAYS 0 to n-1   •   3. C performs NO bounds checking!", size=11.5, color=PAL["ink"], anchor="middle"))

    svg = wrap_svg(
        "C-4.1",
        "Unit 4 Arrays & Algorithms Architecture",
        "Overview of 1D/2D memory layout, function decay semantics, and foundational search/sort algorithms",
        "\n  ".join(parts),
    )
    return _meta(
        "c-unit4-map",
        "sub-c-u4",
        "C-4.1",
        "Unit 4 Arrays & Algorithms Architecture",
        "Unit 4 architecture diagram linking 1D contiguous arrays, 2D row-major matrices, pointer decay in function calls, and linear search / bubble sort algorithms.",
        ["unit4", "arrays", "matrices", "searching", "sorting", "memory"],
        svg,
    )


def _d17_1d_array_memory() -> dict:
    parts = []
    # Declaration banner
    parts.append(f'<rect x="36" y="102" width="888" height="46" rx="10" fill="#23201E"/>')
    parts.append(_txt(56, 130, "int a[5] = { 10, 25, 42, 18, 99 };", size=14, color="#9AD1A8", weight="700", mono=True))
    parts.append(_pill(626, 112, 134, 26, "sizeof(int) = 4B", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], size=11))
    parts.append(_pill(772, 112, 136, 26, "Total = 20 Bytes", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11))

    # Contiguous Cells
    vals = [10, 25, 42, 18, 99]
    addrs = ["0x1000", "0x1004", "0x1008", "0x100C", "0x1010"]
    x0, cw, ch = 80, 160, 88
    y0 = 198
    parts.append(_txt(80, 174, "Base Address (a == &a[0])", size=11.5, color=PAL["moss"], weight="700"))
    parts.append(arrow(160, 178, 160, 195, PAL["moss"], "arr-moss"))

    for i, (val, addr) in enumerate(zip(vals, addrs)):
        cx = x0 + i * cw
        is_hl = i == 2
        fill = PAL["moss_bg"] if is_hl else PAL["card"]
        st = PAL["moss"] if is_hl else PAL["ink2"]
        sw = 2.4 if is_hl else 1.6
        parts.append(f'<rect x="{cx}" y="{y0}" width="{cw}" height="{ch}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')
        # Index header pill above cell
        parts.append(_pill(cx + 42, y0 - 30, 76, 22, f"a[{i}]", fill=PAL["moss_bg"] if is_hl else PAL["rail"], stroke=st, color=PAL["moss"] if is_hl else PAL["ink"], size=11.5))
        # Value inside cell
        parts.append(_txt(cx + cw / 2, y0 + 46, str(val), size=22, color=PAL["moss"] if is_hl else PAL["ink"], weight="700", anchor="middle", mono=True))
        parts.append(_txt(cx + cw / 2, y0 + 72, "4 bytes (32-bit)", size=11, color=PAL["muted"], anchor="middle"))
        # Hex address below
        parts.append(_txt(cx + cw / 2, y0 + ch + 24, addr, size=12.5, color=PAL["clay"] if is_hl else PAL["slate"], weight="700", anchor="middle", mono=True))
        if i < 4:
            parts.append(_txt(cx + cw, y0 + ch + 44, "+4B", size=11, color=PAL["ochre"], weight="700", anchor="middle", mono=True))
            parts.append(arrow(cx + cw - 22, y0 + ch + 38, cx + cw + 22, y0 + ch + 38, PAL["ochre"], "arr", width=1.4))

    # Bottom two cards
    parts.append(_card(36, 368, 496, 142, "O(1) Random Access Address Formula", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    parts.append(_pill(52, 412, 464, 32, "Addr(a[i]) = Base_Addr + i * sizeof(type)", fill=PAL["rail"], stroke=PAL["moss"], color=PAL["moss"], size=12.5))
    parts.append(_txt(54, 468, "Worked Example for a[2] (highlighted above):", size=12, color=PAL["ink"], weight="700"))
    parts.append(_txt(54, 492, "Addr(a[2]) = 0x1000 + (2 * 4) = 0x1008  ->  Value 42", size=12, color=PAL["clay"], weight="700", mono=True))

    parts.append(_card(550, 368, 374, 142, "Critical C Memory Facts", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(_txt(566, 424, "• Array name 'a' evaluates to &a[0] = 0x1000.", size=11.5, color=PAL["ink"]))
    parts.append(_txt(566, 448, "• Adjacent elements have ZERO gap in RAM.", size=11.5, color=PAL["ink"]))
    parts.append(_txt(566, 472, "• Accessing a[5] reads 0x1014 (Out-of-Bounds", size=11.5, color=PAL["brick"], weight="700"))
    parts.append(_txt(578, 492, "Undefined Behavior — no runtime error!).", size=11.5, color=PAL["brick"]))

    svg = wrap_svg(
        "C-4.2",
        "1D Array Contiguous RAM Layout & Address Formula",
        "Byte-exact layout of int a[5] from 0x1000 to 0x1010 proving constant-time O(1) indexing",
        "\n  ".join(parts),
    )
    return _meta(
        "c-1d-array-memory",
        "sub-c-u4",
        "C-4.2",
        "1D Array Contiguous RAM Layout & Address Formula",
        "Contiguous memory map of int a[5] showing 4-byte hex addresses 0x1000..0x1010, zero-based indices, and the O(1) offset formula Base + i * sizeof(int).",
        ["1d-array", "memory", "hex-address", "contiguous", "indexing"],
        svg,
    )


def _d18_2d_array_row_major() -> dict:
    parts = []
    # Top-Left: Logical 3x3 Matrix
    parts.append(_card(36, 102, 316, 224, "Logical 3x3 Matrix: int m[3][3]", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    mat = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    row_cols = [(PAL["moss_bg"], PAL["moss"]), (PAL["slate_bg"], PAL["slate"]), (PAL["clay_bg"], PAL["clay"])]
    mx0, my0, mw, mh = 104, 166, 72, 46
    for j in range(3):
        parts.append(_txt(mx0 + j * mw + mw / 2, 158, f"j={j}", size=11.5, color=PAL["muted"], weight="700", anchor="middle", mono=True))
    for i in range(3):
        bg, col = row_cols[i]
        parts.append(_txt(mx0 - 24, my0 + i * mh + 28, f"i={i}", size=11.5, color=col, weight="700", anchor="middle", mono=True))
        for j in range(3):
            cx, cy = mx0 + j * mw, my0 + i * mh
            hl = (i == 1 and j == 2)
            parts.append(f'<rect x="{cx+2}" y="{cy+2}" width="{mw-4}" height="{mh-4}" rx="6" fill="{PAL["ochre_bg"] if hl else bg}" stroke="{PAL["ochre"] if hl else col}" stroke-width="{2.4 if hl else 1.4}"/>')
            parts.append(_txt(cx + mw / 2, cy + 29, str(mat[i][j]), size=15, color=PAL["ochre"] if hl else col, weight="700", anchor="middle", mono=True))

    # Top-Right: Formula & Worked Calculation
    parts.append(_card(372, 102, 552, 224, "C Row-Major Linearization Formula (Rows Stored Back-to-Back)", PAL["ochre_bg"], PAL["ochre"], PAL["ochre_bd"]))
    parts.append(_pill(390, 148, 516, 34, "Addr(m[i][j]) = Base + ( i * C + j ) * sizeof(type)", fill="#23201E", stroke=PAL["ink"], color="#F5D08A", size=12.5))
    parts.append(_txt(394, 206, "Given:  Rows R = 3,  Cols C = 3,  Base = 0x2000,  sizeof(int) = 4B", size=12, color=PAL["ink"], mono=True))
    parts.append(_txt(394, 234, "Target Element:  m[1][2] = 6   (Row i = 1, Col j = 2)", size=12.5, color=PAL["ochre"], weight="700", mono=True))
    parts.append(_txt(394, 260, "Flat Offset = (1 * 3 + 2) = 5 elements after Base", size=12, color=PAL["ink2"], mono=True))
    parts.append(_txt(394, 286, "Address     = 0x2000 + (5 * 4) = 0x2000 + 20 = 0x2014", size=12.5, color=PAL["clay"], weight="700", mono=True))
    parts.append(_txt(394, 310, "Tip: Column count C is mandatory when passing a 2D array to a function!", size=11.5, color=PAL["muted"]))

    # Mapping Arrow
    parts.append(arrow(194, 326, 194, 354, PAL["slate"], "arr-slate", "Flattened in RAM", 72, 2))

    # Bottom: Linear RAM Strip (9 cells)
    parts.append(_card(36, 358, 888, 152, "Actual Physical RAM: Linear Row-Major Storage (36 Contiguous Bytes)", PAL["rail"], PAL["ink"]))
    lx0, lw, lh = 54, 94, 48
    ly0 = 420
    # Row group brackets above cells
    group_labels = [("Row 0 (i=0)", PAL["moss"]), ("Row 1 (i=1)", PAL["slate"]), ("Row 2 (i=2)", PAL["clay"])]
    for g_i, (glbl, gcol) in enumerate(group_labels):
        gx = lx0 + g_i * 3 * lw
        gw = 3 * lw - 4
        parts.append(f'<rect x="{gx}" y="396" width="{gw}" height="18" rx="4" fill="{PAL["card"]}" stroke="{gcol}" stroke-width="1.2"/>')
        parts.append(_txt(gx + gw / 2, 409, glbl, size=11, color=gcol, weight="700", anchor="middle", mono=True))

    flat_vals = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    for idx, v in enumerate(flat_vals):
        r, c = divmod(idx, 3)
        bg, col = row_cols[r]
        hl = (r == 1 and c == 2)
        cx = lx0 + idx * lw
        addr = f"0x{0x2000 + idx*4:04X}"
        parts.append(f'<rect x="{cx}" y="{ly0}" width="{lw-2}" height="{lh}" fill="{PAL["ochre_bg"] if hl else bg}" stroke="{PAL["ochre"] if hl else col}" stroke-width="{2.3 if hl else 1.4}"/>')
        parts.append(_txt(cx + (lw - 2) / 2, ly0 + 20, f"m[{r}][{c}]", size=11, color=PAL["muted"], anchor="middle", mono=True))
        parts.append(_txt(cx + (lw - 2) / 2, ly0 + 40, str(v), size=14, color=PAL["ochre"] if hl else col, weight="700", anchor="middle", mono=True))
        parts.append(_txt(cx + (lw - 2) / 2, ly0 + lh + 20, addr, size=11, color=PAL["clay"] if hl else PAL["ink2"], weight="700" if hl else "400", anchor="middle", mono=True))

    svg = wrap_svg(
        "C-4.3",
        "2D Array Row-Major Mapping into Linear RAM",
        "How C flattens int m[3][3] row-by-row into 1D memory using Base + (i*C + j)*size",
        "\n  ".join(parts),
    )
    return _meta(
        "c-2d-array-row-major",
        "sub-c-u4",
        "C-4.3",
        "2D Array Row-Major Mapping into Linear RAM",
        "Mapping of a 3x3 logical C matrix into flat physical RAM in Row-Major order with worked address calculation for m[1][2] at 0x2014.",
        ["2d-array", "row-major", "matrix", "memory-layout", "formula"],
        svg,
    )


def _d19_linear_search_trace() -> dict:
    parts = []
    # Top banner
    parts.append(f'<rect x="36" y="102" width="888" height="42" rx="10" fill="{PAL["slate_bg"]}" stroke="{PAL["slate_bd"]}"/>')
    parts.append(_txt(54, 128, "Array: int a[6] = { 14, 7, 29, 42, 55, 11 }", size=13, color=PAL["ink"], weight="700", mono=True))
    parts.append(_pill(734, 110, 174, 26, "Search Key = 42", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=12))

    arr = [14, 7, 29, 42, 55, 11]
    steps = [
        (0, "a[0] == 42 ?  (14 != 42)", "Miss", False),
        (1, "a[1] == 42 ?  (7 != 42)", "Miss", False),
        (2, "a[2] == 42 ?  (29 != 42)", "Miss", False),
        (3, "a[3] == 42 ?  (42 == 42)", "FOUND @ idx 3!", True),
    ]
    for s_idx, (cur, cmp_txt, badge, found) in enumerate(steps):
        ry = 160 + s_idx * 60
        parts.append(_txt(42, ry + 26, f"Step {s_idx+1}", size=12, color=PAL["moss"] if found else PAL["ink2"], weight="700", mono=True))
        parts.append(_txt(42, ry + 42, f"i = {cur}", size=11, color=PAL["muted"], mono=True))
        for j, val in enumerate(arr):
            cx = 114 + j * 82
            if j == cur:
                bg = PAL["moss_bg"] if found else PAL["clay_bg"]
                st = PAL["moss"] if found else PAL["clay"]
                sw = 2.2
            elif j < cur:
                bg, st, sw = PAL["rail"], PAL["border"], 1.1
            else:
                bg, st, sw = PAL["card"], PAL["border_strong"], 1.3
            parts.append(f'<rect x="{cx}" y="{ry}" width="74" height="44" rx="8" fill="{bg}" stroke="{st}" stroke-width="{sw}"/>')
            parts.append(_txt(cx + 37, ry + 15, f"[{j}]", size=11, color=PAL["muted"], anchor="middle", mono=True))
            parts.append(_txt(cx + 37, ry + 35, str(val), size=14, color=st if j == cur else PAL["ink"], weight="700", anchor="middle", mono=True))

        parts.append(_txt(624, ry + 27, cmp_txt, size=11.5, color=PAL["ink"], mono=True))
        parts.append(_pill(804, ry + 10, 120, 26, badge, fill=PAL["moss_bg"] if found else PAL["clay_bg"], stroke=PAL["moss"] if found else PAL["clay"], color=PAL["moss"] if found else PAL["clay"], size=11))

    # Bottom 3 Complexity Cards
    cards = [
        ("Best Case: O(1)", "Key found at a[0]", "Only 1 comparison needed", PAL["moss_bg"], PAL["moss"]),
        ("Average Case: O(n)", "Key near middle", "(n + 1) / 2 comparisons", PAL["ochre_bg"], PAL["ochre"]),
        ("Worst Case: O(n)", "At a[n-1] or absent", "All n comparisons; no sort needed", PAL["clay_bg"], PAL["clay"]),
    ]
    cw, cgap = 282, 21
    for i, (t, s1, s2, bg, col) in enumerate(cards):
        cx = 36 + i * (cw + cgap)
        parts.append(f'<rect x="{cx}" y="410" width="{cw}" height="100" rx="12" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
        parts.append(_txt(cx + 16, 438, t, size=13.5, color=col, weight="700", mono=True))
        parts.append(_txt(cx + 16, 464, s1, size=12, color=PAL["ink"], weight="600"))
        parts.append(_txt(cx + 16, 488, s2, size=11.5, color=PAL["ink2"]))

    svg = wrap_svg(
        "C-4.4",
        "Linear Search Step-by-Step Trace & Complexity",
        "Sequential scan for key = 42 across an unsorted array comparing Best O(1) vs Worst O(n)",
        "\n  ".join(parts),
    )
    return _meta(
        "c-linear-search-trace",
        "sub-c-u4",
        "C-4.4",
        "Linear Search Step-by-Step Trace & Complexity",
        "Four-step Linear Search trace locating key 42 at index 3, paired with Best O(1), Average O(n), and Worst O(n) complexity breakdowns.",
        ["linear-search", "searching", "algorithm-trace", "complexity", "arrays"],
        svg,
    )


def _d20_bubble_sort_passes() -> dict:
    parts = []
    # Top banner
    parts.append(f'<rect x="36" y="100" width="888" height="38" rx="9" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>')
    parts.append(_txt(54, 124, "Initial Array (n = 5):   [ 5, 1, 4, 2, 8 ]   ->   Goal: Ascending Order", size=12.5, color=PAL["ink"], weight="700", mono=True))
    parts.append(_pill(748, 107, 162, 24, "Adjacent Swap Sort", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11))

    def draw_row(x0, y0, vals, pair_idx, locked_from, action, swapped):
        for i, v in enumerate(vals):
            cx = x0 + i * 52
            if i >= locked_from:
                bg, st = PAL["moss_bg"], PAL["moss"]
            elif i in (pair_idx, pair_idx + 1):
                bg = PAL["clay_bg"] if swapped else PAL["ochre_bg"]
                st = PAL["clay"] if swapped else PAL["ochre"]
            else:
                bg, st = PAL["card"], PAL["border_strong"]
            parts.append(f'<rect x="{cx}" y="{y0}" width="44" height="34" rx="6" fill="{bg}" stroke="{st}" stroke-width="1.6"/>')
            parts.append(_txt(cx + 22, y0 + 22, str(v), size=13, color=st if (i >= locked_from or i in (pair_idx, pair_idx + 1)) else PAL["ink"], weight="700", anchor="middle", mono=True))
        parts.append(_pill(x0 + 266, y0 + 5, 138, 24, action, fill=PAL["clay_bg"] if swapped else PAL["rail"], stroke=PAL["clay"] if swapped else PAL["border_strong"], color=PAL["clay"] if swapped else PAL["ink2"], size=11))

    # Left Card: Pass 1
    parts.append(_card(36, 150, 434, 294, "Pass 1 (i = 0): Bubbles Largest (8) to End", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    p1 = [
        ([5, 1, 4, 2, 8], 0, 5, "5>1 SWAP", True),
        ([1, 5, 4, 2, 8], 1, 5, "5>4 SWAP", True),
        ([1, 4, 5, 2, 8], 2, 5, "5>2 SWAP", True),
        ([1, 4, 2, 5, 8], 3, 5, "5<8 keep", False),
    ]
    for idx, (arr, pi, lf, act, sw) in enumerate(p1):
        draw_row(50, 198 + idx * 50, arr, pi, lf, act, sw)
    parts.append(_pill(50, 404, 404, 26, "End Pass 1: [ 1, 4, 2, 5 | 8 ]  (8 locked!)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))

    # Right Card: Pass 2 + Pass 3
    parts.append(_card(490, 150, 434, 294, "Pass 2 (i = 1): Bubbles Next Largest (5)", PAL["slate_bg"], PAL["slate"], PAL["slate_bd"]))
    p2 = [
        ([1, 4, 2, 5, 8], 0, 4, "1<4 keep", False),
        ([1, 4, 2, 5, 8], 1, 4, "4>2 SWAP", True),
        ([1, 2, 4, 5, 8], 2, 4, "4<5 keep", False),
    ]
    for idx, (arr, pi, lf, act, sw) in enumerate(p2):
        draw_row(504, 198 + idx * 50, arr, pi, lf, act, sw)
    parts.append(_pill(504, 356, 404, 28, "End Pass 2: [ 1, 2, 4 | 5, 8 ]  (5, 8 locked!)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))
    parts.append(_pill(504, 398, 404, 32, "Pass 3: 0 Swaps -> Early Exit! Sorted: [1,2,4,5,8]", fill=PAL["ochre_bg"], stroke=PAL["ochre"], color=PAL["ochre"], size=11.5))

    # Bottom Analysis Bar
    parts.append(f'<rect x="36" y="458" width="888" height="52" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>')
    parts.append(_txt(480, 480, "Total Comparisons (Worst): (n-1) + (n-2) + ... + 1 = n(n-1)/2 = O(n^2)", size=12.5, color=PAL["ink"], weight="700", anchor="middle", mono=True))
    parts.append(_txt(480, 500, "Best Case (with swapped flag): O(n)   •   Auxiliary Space: O(1) In-Place   •   Stable Sort (preserves equal order)", size=11.5, color=PAL["ink2"], anchor="middle"))

    svg = wrap_svg(
        "C-4.5",
        "Bubble Sort Pass-by-Pass Trace & Complexity",
        "Adjacent comparisons and swaps bubbling largest elements into their final sorted slots",
        "\n  ".join(parts),
    )
    return _meta(
        "c-bubble-sort-passes",
        "sub-c-u4",
        "C-4.5",
        "Bubble Sort Pass-by-Pass Trace & Complexity",
        "Visual trace of Bubble Sort Pass 1 and Pass 2 on [5,1,4,2,8], showing adjacent swaps, locked sorted suffix, early-exit optimization, and O(n^2) comparison count.",
        ["bubble-sort", "sorting", "swaps", "complexity", "arrays"],
        svg,
    )


def _d21_array_function_decay() -> dict:
    parts = []
    # Left Panel: Array Passing (Pointer Decay)
    parts.append(_card(36, 102, 514, 408, "A. Passing an Array -> Decays to Base Pointer", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(_txt(52, 156, "main() Stack Frame — owns int a[5]:", size=12, color=PAL["ink"], weight="700"))
    parts.append(_pill(386, 139, 142, 22, "a[1]: 20 -> 99!", fill=PAL["brick_bg"], stroke=PAL["brick"], color=PAL["brick"], size=11))
    vals = [10, 99, 30, 40, 50]
    for i, v in enumerate(vals):
        cx = 54 + i * 94
        mut = i == 1
        parts.append(f'<rect x="{cx}" y="168" width="88" height="56" rx="6" fill="{PAL["clay_bg"] if mut else PAL["card"]}" stroke="{PAL["brick"] if mut else PAL["moss"]}" stroke-width="{2.2 if mut else 1.5}"/>')
        parts.append(_txt(cx + 44, 186, f"a[{i}]", size=11, color=PAL["muted"], anchor="middle", mono=True))
        parts.append(_txt(cx + 44, 210, str(v), size=15, color=PAL["brick"] if mut else PAL["ink"], weight="700", anchor="middle", mono=True))
        parts.append(_txt(cx + 44, 240, f"0x{0x1000+i*4:04X}", size=11, color=PAL["slate"], anchor="middle", mono=True))

    # Call arrow down
    parts.append(arrow(98, 250, 98, 316, PAL["clay"], "arr-clay", "f(a, 5) passes 0x1000", 88, 0))

    # Callee frame
    parts.append(f'<rect x="54" y="320" width="478" height="122" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.6"/>')
    parts.append(_txt(68, 344, "void f(int arr[], int n)   // compiler sees: int *arr", size=12, color=PAL["ochre"], weight="700", mono=True))
    parts.append(rect_box(70, 358, 168, 42, "arr = 0x1000", "Pointer (NOT a copy!)", fill=PAL["card"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=12, mono=True))
    parts.append(rect_box(252, 358, 96, 42, "n = 5", "Size copy", fill=PAL["card"], stroke=PAL["ink2"], title_size=12, mono=True))
    parts.append(rect_box(362, 358, 156, 42, "arr[1] = 99;", "Mutates 0x1004!", fill=PAL["brick_bg"], stroke=PAL["brick"], title_color=PAL["brick"], title_size=12, mono=True))
    # Back-mutation arrow from arr[1]=99 up to a[1]
    parts.append(_poly_arrow([(440, 356), (440, 298), (192, 298), (192, 252)], PAL["brick"], "arr-clay", width=2.0, dashed=True))
    parts.append(_txt(293, 426, "Inside f(): sizeof(arr) = 8B (pointer), NOT 20B!", size=11.5, color=PAL["clay"], weight="700", anchor="middle", mono=True))
    parts.append(_pill(54, 460, 478, 30, "Result: Caller's a[1] IS modified in place!", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=12))

    # Right Panel: Scalar Passing (Call by Value)
    parts.append(_card(568, 102, 356, 408, "B. Passing Scalar -> Call by Value", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    parts.append(_txt(584, 156, "main() Stack Frame:", size=12, color=PAL["ink"], weight="700"))
    parts.append(rect_box(646, 170, 200, 58, "int k = 10", "Address: 0x2000", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=14, mono=True))
    parts.append(arrow(746, 228, 746, 316, PAL["moss"], "arr-moss", "inc(k) copies value 10", 84, 4))

    parts.append(f'<rect x="586" y="320" width="320" height="122" rx="10" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.6"/>')
    parts.append(_txt(600, 344, "void inc(int x)", size=12.5, color=PAL["slate"], weight="700", mono=True))
    parts.append(rect_box(600, 358, 144, 48, "x = 10 -> 99", "Separate 0x2040", fill=PAL["card"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=12, mono=True))
    parts.append(rect_box(758, 358, 134, 48, "x = 99;", "Local copy only", fill=PAL["card"], stroke=PAL["ink2"], title_size=12, mono=True))
    parts.append(_txt(746, 428, "No pointer link back to 0x2000", size=11.5, color=PAL["slate"], weight="700", anchor="middle"))
    parts.append(_pill(586, 460, 320, 30, "Result: main()'s k stays 10!", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=12))

    svg = wrap_svg(
        "C-4.6",
        "Array-to-Pointer Decay vs Scalar Call-by-Value",
        "Why modifying arr[i] inside a function mutates caller memory while modifying a scalar copy does not",
        "\n  ".join(parts),
    )
    return _meta(
        "c-array-function-decay",
        "sub-c-u4",
        "C-4.6",
        "Array-to-Pointer Decay vs Scalar Call-by-Value",
        "Memory comparison illustrating how passing an array decays to its base pointer (0x1000) allowing in-place mutation, contrasted with scalar call-by-value copying.",
        ["array-decay", "functions", "call-by-value", "pointers", "memory"],
        svg,
    )


def _d22_struct_vs_union_bridge() -> dict:
    parts = []
    # Left Panel: struct Student
    parts.append(_card(36, 102, 434, 344, "A. struct Student — Sequential Sum-of-Bytes", PAL["moss_bg"], PAL["moss"], PAL["moss_bd"]))
    parts.append(f'<rect x="52" y="144" width="402" height="106" rx="8" fill="#23201E"/>')
    s_code = [
        ("struct Student {", "#9AD1A8"),
        ("  int   id;      // 4 bytes (0x3000)", "#FAF8F3"),
        ("  float cgpa;    // 4 bytes (0x3004)", "#9BC4E2"),
        ("  char  grade;   // 1 byte  (0x3008)", "#F5D08A"),
        ("};  // +3B align pad => Total 12B", "#A8A29E"),
    ]
    for i, (ln, col) in enumerate(s_code):
        parts.append(_txt(64, 166 + i * 19, ln, size=11.5, color=col, mono=True))

    parts.append(_txt(54, 274, "Contiguous Separate Slots in RAM:", size=12, color=PAL["ink"], weight="700"))
    # Proportional memory blocks (4B=126px, 4B=126px, 1B=56px, pad 3B=92px -> total 400px)
    s_blocks = [
        (54, 126, "id (4B)", "101", "0x3000", PAL["moss_bg"], PAL["moss"]),
        (180, 126, "cgpa (4B)", "8.9", "0x3004", PAL["slate_bg"], PAL["slate"]),
        (306, 62, "gr(1B)", "'A'", "0x3008", PAL["ochre_bg"], PAL["ochre"]),
        (368, 86, "pad 3B", "---", "0x3009", PAL["rail"], PAL["muted"]),
    ]
    for bx, bw, lbl, val, addr, bg, col in s_blocks:
        parts.append(f'<rect x="{bx}" y="286" width="{bw}" height="62" fill="{bg}" stroke="{col}" stroke-width="1.6"/>')
        parts.append(_txt(bx + bw / 2, 308, lbl, size=11, color=col, weight="700", anchor="middle", mono=True))
        parts.append(_txt(bx + bw / 2, 332, val, size=13, color=PAL["ink"], weight="700", anchor="middle", mono=True))
        parts.append(_txt(bx + bw / 2, 366, addr, size=11, color=PAL["muted"], anchor="middle", mono=True))

    parts.append(_pill(54, 382, 400, 26, "sizeof(struct Student) = 12 Bytes (Sum + Pad)", fill=PAL["moss_bg"], stroke=PAL["moss"], color=PAL["moss"], size=11.5))
    parts.append(_txt(253, 430, "All 3 members live simultaneously without overwriting!", size=11.5, color=PAL["moss"], weight="700", anchor="middle"))

    # Right Panel: union Data
    parts.append(_card(490, 102, 434, 344, "B. union Data — Overlapping Max-Size Memory", PAL["clay_bg"], PAL["clay"], PAL["clay_bd"]))
    parts.append(f'<rect x="506" y="144" width="402" height="106" rx="8" fill="#23201E"/>')
    u_code = [
        ("union Data {", "#F3B59B"),
        ("  int   i;       // 4 bytes @ 0x4000", "#FAF8F3"),
        ("  float f;       // 4 bytes @ 0x4000", "#9BC4E2"),
        ("  char  c;       // 1 byte  @ 0x4000", "#F5D08A"),
        ("};  // Shared block => max(4,4,1) = 4B", "#A8A29E"),
    ]
    for i, (ln, col) in enumerate(u_code):
        parts.append(_txt(518, 166 + i * 19, ln, size=11.5, color=col, mono=True))

    parts.append(_txt(508, 274, "All Members Overlap Starting at 0x4000:", size=12, color=PAL["ink"], weight="700"))
    # 4 shared byte columns
    ux0, ubw = 574, 80
    for b in range(4):
        parts.append(f'<rect x="{ux0+b*ubw}" y="284" width="{ubw}" height="82" fill="{PAL["bg"]}" stroke="{PAL["border_strong"]}" stroke-dasharray="4,3"/>')
        parts.append(_txt(ux0 + b * ubw + ubw / 2, 378, f"0x400{b}", size=11, color=PAL["muted"], anchor="middle", mono=True))
    # Stacked overlapping member bars
    parts.append(f'<rect x="{ux0+2}" y="288" width="{4*ubw-4}" height="22" rx="5" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.4"/>')
    parts.append(_txt(ux0 + 2 * ubw, 303, "int i  (Bytes 0..3)", size=11, color=PAL["moss"], weight="700", anchor="middle", mono=True))
    parts.append(f'<rect x="{ux0+2}" y="314" width="{4*ubw-4}" height="22" rx="5" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.4"/>')
    parts.append(_txt(ux0 + 2 * ubw, 329, "float f  (Bytes 0..3)", size=11, color=PAL["slate"], weight="700", anchor="middle", mono=True))
    parts.append(f'<rect x="{ux0+2}" y="340" width="{ubw-4}" height="22" rx="5" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.4"/>')
    parts.append(_txt(ux0 + ubw / 2, 355, "char c", size=11, color=PAL["ochre"], weight="700", anchor="middle", mono=True))
    parts.append(_txt(508, 326, "SHARED", size=11, color=PAL["clay"], weight="700", mono=True))

    parts.append(_pill(508, 386, 400, 26, "sizeof(union Data) = 4 Bytes (max member)", fill=PAL["clay_bg"], stroke=PAL["clay"], color=PAL["clay"], size=11.5))
    parts.append(_txt(707, 430, "Only ONE member valid at a time; writing f overwrites i!", size=11.5, color=PAL["brick"], weight="700", anchor="middle"))

    # Bottom Sem-II Bridge Bar
    parts.append(f'<rect x="36" y="458" width="888" height="52" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
    parts.append(_pill(50, 471, 134, 26, "SEM-II BRIDGE", fill=PAL["ochre"], stroke=PAL["ochre"], color="#FAF8F3", size=11))
    parts.append(_txt(198, 480, "Use struct to group heterogeneous record fields (Student, Employee, Node).", size=12, color=PAL["ink"], weight="700"))
    parts.append(_txt(198, 500, "Use union for memory-constrained variants, protocol packets, or hardware registers.", size=11.5, color=PAL["ink2"]))

    svg = wrap_svg(
        "C-4.7",
        "Sem-II Bridge: struct (Sequential) vs union (Shared RAM)",
        "Contrasting sum-of-bytes struct records against overlapping max-size union memory",
        "\n  ".join(parts),
    )
    return _meta(
        "c-struct-vs-union-bridge",
        "sub-c-u4",
        "C-4.7",
        "Sem-II Bridge: struct (Sequential) vs union (Shared RAM)",
        "Forward-looking Sem-II bridge diagram contrasting struct sequential memory allocation (sum of fields plus padding) with union overlapping shared memory (max member size).",
        ["struct", "union", "memory-layout", "sizeof", "sem2-bridge"],
        svg,
    )


def get_c_diagrams() -> list[dict]:
    """Return all 22 Warm-Editorial C Programming diagrams for sub-c."""
    return [
        # Unit 1 (6)
        _d01_unit1_map(),
        _d02_compilation_pipeline(),
        _d03_flowchart_symbols(),
        _d04_program_structure(),
        _d05_datatypes_ruler(),
        _d06_operator_precedence(),
        # Unit 2 (5)
        _d07_unit2_map(),
        _d08_ifelse_switch_flow(),
        _d09_loops_comparison(),
        _d10_nested_loop_matrix(),
        _d11_break_continue_flow(),
        # Unit 3 (4)
        _d12_unit3_map(),
        _d13_call_stack_frames(),
        _d14_recursion_tree(),
        _d15_storage_classes(),
        # Unit 4 (7)
        _d16_unit4_map(),
        _d17_1d_array_memory(),
        _d18_2d_array_row_major(),
        _d19_linear_search_trace(),
        _d20_bubble_sort_passes(),
        _d21_array_function_decay(),
        _d22_struct_vs_union_bridge(),
    ]
