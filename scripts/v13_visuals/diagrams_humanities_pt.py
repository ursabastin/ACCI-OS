"""24 Warm-Editorial SVG diagrams for Humanities & Physical Education (ACCI OS v1.3.0).

Subjects covered:
- sub-eng (8 diagrams): Literary Gleam maps & English Grammar visual guides
- sub-evs (6 diagrams): Environmental Science ecosystems, energy & biodiversity
- sub-iks (6 diagrams): Indian Knowledge System philosophy, sciences & Ayurveda
- sub-pt  (4 diagrams): Physical Education attendance roadmap, drills, yoga & fitness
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
    diamond,
    oval,
    table_svg,
)


def _item(
    id_: str,
    subject_id: str,
    unit_id: str,
    fig_code: str,
    title: str,
    caption: str,
    tags: list,
    svg: str,
) -> dict:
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


def _pill(x: float, y: float, w: float, h: float, text: str, fill: str, stroke: str, color: str, size: float = 10.5, mono: bool = True) -> str:
    font = FONT_MONO if mono else FONT_SANS
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        f'<text x="{x+w/2}" y="{y+h/2+3.8}" text-anchor="middle" font-family="{font}" font-size="{size}" font-weight="700" fill="{color}">{esc(text)}</text>'
    )


def _badge(x: float, y: float, w: float, h: float, text: str, fill: str, stroke: str, color: str, size: float = 10.5, mono: bool = True, rx: float = 6) -> str:
    font = FONT_MONO if mono else FONT_SANS
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>'
        f'<text x="{x+w/2}" y="{y+h/2+3.8}" text-anchor="middle" font-family="{font}" font-size="{size}" font-weight="700" fill="{color}">{esc(text)}</text>'
    )


def _txt(x: float, y: float, text: str, size: float = 12, color: str = None, weight: str = "400", anchor: str = "start", mono: bool = False) -> str:
    color = color or PAL["ink"]
    font = FONT_MONO if mono else FONT_SANS
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}">{esc(text)}</text>'


# =============================================================================
# ENGLISH LITERATURE & GRAMMAR (sub-eng, 8 diagrams)
# =============================================================================

def _d01_eng_literary_gleam_matrix() -> dict:
    # 4-Text Literary Gleam Visual Matrix
    parts = []
    # Column headers bar
    cols = [
        (32, 238, "TEXT & AUTHOR"),
        (278, 142, "GENRE & SETTING"),
        (428, 240, "CORE THEME"),
        (676, 252, "KEY LITERARY DEVICE"),
    ]
    for cx, cw, label in cols:
        parts.append(
            f'<rect x="{cx}" y="96" width="{cw}" height="30" rx="8" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.2"/>'
            + _txt(cx + cw / 2, 115, label, 11, PAL["ink2"], "700", "middle", mono=True)
        )

    rows = [
        (
            "01", "Engine Trouble", "R. K. Narayan",
            "Comic Short Story", "Malgudi Town",
            "Bureaucratic absurdity & irony", "of unexpected material fortune",
            "Situational Irony & Satire", "Earthquake resolves what man cannot",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"],
        ),
        (
            "02", "The Gift of the Magi", "O. Henry",
            "Twist Short Story", "Christmas Eve, NYC",
            "Selfless sacrificial love outshines", "poverty and material possessions",
            "Dramatic & Cosmic Irony", "Double sacrifice of hair & watch",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"],
        ),
        (
            "03", "A Red, Red Rose", "Robert Burns",
            "Lyric Ballad (4x4)", "Scottish Romantic",
            "Eternal, unwavering devotion", "transcending time and distance",
            "Simile & Hyperbole", "Rose, melody, seas gang dry",
            PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"],
        ),
        (
            "04", "Felling of Banyan Tree", "Dilip Chitre",
            "Autobiog. Poem", "Baroda -> Mumbai",
            "Ecological grief, ancestral roots", "& trauma of urban displacement",
            "Personification & Symbolism", "200-year tree = living lineage",
            PAL["slate"], PAL["slate_bg"], PAL["slate_bd"],
        ),
    ]

    for i, r in enumerate(rows):
        num, title, author, genre, setting, th1, th2, dev1, dev2, col, bg, bd = r
        ry = 136 + i * 84
        # Full row card
        parts.append(f'<rect x="32" y="{ry}" width="896" height="74" rx="12" fill="{PAL["card"]}" stroke="{bd}" stroke-width="1.5"/>')
        # Left accent strip
        parts.append(f'<rect x="32" y="{ry}" width="10" height="74" rx="5" fill="{col}"/>')
        # Vertical subtle dividers
        for dx in (274, 424, 672):
            parts.append(f'<line x1="{dx}" y1="{ry+10}" x2="{dx}" y2="{ry+64}" stroke="{PAL["border"]}" stroke-width="1"/>')
        # Col 1: Badge + Title + Author
        parts.append(_badge(50, ry + 13, 30, 22, num, bg, bd, col, 10.5))
        parts.append(_txt(88, ry + 29, title, 12.2, PAL["ink"], "700"))
        parts.append(_txt(88, ry + 52, author, 11.5, col, "700"))
        # Col 2: Genre & Setting
        parts.append(_txt(286, ry + 30, genre, 11.8, PAL["ink"], "700"))
        parts.append(_txt(286, ry + 51, setting, 11, PAL["muted"], "400"))
        # Col 3: Core Theme
        parts.append(_txt(438, ry + 30, th1, 11.5, PAL["ink2"], "600"))
        parts.append(_txt(438, ry + 50, th2, 11.5, PAL["ink2"], "400"))
        # Col 4: Key Device
        parts.append(_txt(684, ry + 30, dev1, 12, col, "700"))
        parts.append(_txt(684, ry + 51, dev2, 11, PAL["muted"], "400"))

    # Bottom exam formula banner
    parts.append(
        f'<rect x="32" y="476" width="896" height="40" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}" stroke-width="1.3"/>'
        + _txt(50, 500, "EXAM FORMULA:", 11.2, PAL["ochre"], "700", mono=True)
        + _txt(168, 500, "Author & Genre  ->  Core Conflict / Imagery  ->  Named Literary Device  ->  Moral Insight", 11.5, PAL["ink"], "600")
    )

    svg = wrap_svg(
        "ENG-1.0",
        "Literary Gleam — Master 4-Text Visual Matrix",
        "Comparative syllabus blueprint covering prescribed Prose (Narayan, O. Henry) and Poetry (Burns, Chitre)",
        "\n  ".join(parts),
    )
    return _item(
        "eng-literary-gleam-matrix",
        "sub-eng",
        "sub-eng-u1",
        "ENG-1.0",
        "Literary Gleam — Master 4-Text Visual Matrix",
        "Side-by-side comparison of Engine Trouble, The Gift of the Magi, A Red, Red Rose, and The Felling of the Banyan Tree by author, genre, theme, and literary device.",
        ["english", "literary-gleam", "prose", "poetry", "matrix"],
        svg,
    )


def _d02_eng_engine_trouble_arc() -> dict:
    parts = []
    # Background curved plot-arc path rising to climax (Stage 4) and dropping into comic resolution (Stage 5)
    parts.append(
        f'<path d="M 110,368 C 210,360 245,270 300,258 C 365,244 430,178 480,176 C 535,174 600,136 662,148 C 725,160 775,288 848,318" '
        f'fill="none" stroke="{PAL["clay_bd"]}" stroke-width="5" stroke-dasharray="9,6"/>'
    )
    # Tension label along left vertical axis
    parts.append(f'<line x1="44" y1="432" x2="44" y2="112" stroke="{PAL["border_strong"]}" stroke-width="1.5" marker-end="url(#arr)"/>')
    parts.append(f'<text x="34" y="275" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{PAL["muted"]}" transform="rotate(-90 34 275)">COMIC CRISIS TENSION</text>')

    # 5 staged cards carefully staggered so zero cards or nodes overlap
    stages = [
        (
            "STAGE 1 • INCITING", "Lottery Win", "Wins Road Engine", "for 2 annas at", "Gaiety Land fair",
            66, 316, 152, 118, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"], (142, 302)
        ),
        (
            "STAGE 2 • BURDEN", "Municipal Notice", "Rs. 10/month rent", "& vacate order;", "no buyer in town",
            236, 200, 156, 118, PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"], (314, 186)
        ),
        (
            "STAGE 3 • CHAOS", "Elephant Crash", "50 coolies + temple", "elephant + Joseph", "smash brick wall!",
            408, 120, 162, 118, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"], (489, 106)
        ),
        (
            "STAGE 4 • CLIMAX", "Police Lockup", "Narrator jailed;", "Swamiji stunt banned", "by Magistrate",
            586, 178, 158, 118, PAL["brick"], PAL["brick_bg"], "#E4B2AE", (665, 164)
        ),
        (
            "STAGE 5 • RESCUE!", "Earthquake Twist", "Quake drops engine", "into disused well;", "owner pays debts!",
            760, 272, 164, 118, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"], (842, 258)
        ),
    ]

    # Connecting arrows between stage cards
    conns = [
        (218, 342, 234, 286, PAL["ochre"], "arr"),
        (392, 232, 406, 198, PAL["clay"], "arr-clay"),
        (570, 186, 584, 212, PAL["clay"], "arr-clay"),
        (744, 260, 758, 304, PAL["moss"], "arr-moss"),
    ]
    for x1, y1, x2, y2, col, mk in conns:
        parts.append(arrow(x1, y1, x2, y2, color=col, marker=mk, width=2.2))

    for tag, heading, l1, l2, l3, x, y, w, h, col, bg, bd, _ in stages:
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="10" fill="{bg}"/>')
        parts.append(_txt(x + w / 2, y + 16, tag, 9.5, col, "700", "middle", mono=True))
        parts.append(_txt(x + w / 2, y + 46, heading, 13.5, PAL["ink"], "700", "middle"))
        parts.append(_txt(x + w / 2, y + 68, l1, 11, PAL["ink2"], "400", "middle"))
        parts.append(_txt(x + w / 2, y + 85, l2, 11, PAL["ink2"], "400", "middle"))
        parts.append(_txt(x + w / 2, y + 102, l3, 11, col, "600", "middle"))

    # Bottom commentary boxes
    parts.append(
        rect_box(66, 452, 412, 62, "Comic Irony: Prize -> Liability -> Boon",
                 "Good luck becomes debt; an earthquake brings rescue",
                 fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["ink"], title_size=12.5)
    )
    parts.append(
        rect_box(494, 452, 430, 62, "R. K. Narayan's Malgudi Realism",
                 "Ordinary middle-class citizen vs civic bureaucracy",
                 fill=PAL["moss_bg"], stroke=PAL["moss_bd"], title_color=PAL["moss"], title_size=12.5)
    )

    svg = wrap_svg(
        "ENG-1.3",
        "Engine Trouble — Comic Plot Arc (R. K. Narayan)",
        "Five-stage narrative escalation from a 2-anna lottery prize to miraculous earthquake resolution",
        "\n  ".join(parts),
    )
    return _item(
        "eng-engine-trouble-arc",
        "sub-eng",
        "sub-eng-u1",
        "ENG-1.3",
        "Engine Trouble — Comic Plot Arc",
        "Stage-by-stage comic progression of R. K. Narayan's Engine Trouble from the Gaiety Land lottery win through elephant chaos and jail to earthquake rescue.",
        ["english", "engine-trouble", "rk-narayan", "plot-arc", "irony"],
        svg,
    )


def _d03_eng_gift_of_magi_irony() -> dict:
    parts = []
    # Top context banner
    parts.append(
        f'<rect x="260" y="96" width="440" height="34" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>'
        + _txt(480, 117, "POOR FLAT ($8/wk)  •  TWO PRIZED FAMILY TREASURES  •  CHRISTMAS EVE", 10.8, PAL["ink2"], "700", "middle", mono=True)
    )

    # LEFT COLUMN: DELLA
    parts.append(f'<rect x="38" y="144" width="290" height="248" rx="14" fill="{PAL["clay_bg"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.6"/>')
    parts.append(_pill(118, 156, 130, 24, "DELLA YOUNG", PAL["clay"], PAL["clay"], "#FFFFFF", 11))
    parts.append(rect_box(58, 192, 250, 56, "Prized Treasure: Golden Hair", "Cascades below her knees like a waterfall", fill=PAL["card"], stroke=PAL["clay_bd"], title_color=PAL["ink"], title_size=12.5))
    parts.append(arrow(183, 248, 183, 274, color=PAL["clay"], marker="arr-clay", label="Sells for $20", label_dx=54, label_dy=4))
    parts.append(rect_box(58, 278, 250, 56, "Buys: Platinum Fob Chain", "Costs $21 — worthy of Jim's gold watch", fill=PAL["card"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=12.5))
    parts.append(_txt(183, 358, "Budget before sacrifice: $1.87", 11, PAL["muted"], "600", "middle"))
    parts.append(_txt(183, 376, "Now has short curls — no hair for combs", 11, PAL["clay"], "700", "middle"))

    # RIGHT COLUMN: JIM
    parts.append(f'<rect x="632" y="144" width="290" height="248" rx="14" fill="{PAL["slate_bg"]}" stroke="{PAL["slate_bd"]}" stroke-width="1.6"/>')
    parts.append(_pill(712, 156, 130, 24, "JIM DILLINGHAM", PAL["slate"], PAL["slate"], "#FFFFFF", 11))
    parts.append(rect_box(652, 192, 250, 56, "Prized Treasure: Gold Watch", "Inherited from father & grandfather", fill=PAL["card"], stroke=PAL["slate_bd"], title_color=PAL["ink"], title_size=12.5))
    parts.append(arrow(777, 248, 777, 274, color=PAL["slate"], marker="arr-slate", label="Sells watch", label_dx=50, label_dy=4))
    parts.append(rect_box(652, 278, 250, 56, "Buys: Tortoise-Shell Combs", "Jeweled Broadway combs Della longed for", fill=PAL["card"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=12.5))
    parts.append(_txt(777, 358, "Income reduced: $30 -> $20/week", 11, PAL["muted"], "600", "middle"))
    parts.append(_txt(777, 376, "Now has no watch for the platinum chain", 11, PAL["slate"], "700", "middle"))

    # CENTER IRONY CROSSING
    # Crossed dashed arrows connecting each gift to the other's lost treasure
    parts.append(f'<line x1="328" y1="306" x2="626" y2="220" stroke="{PAL["clay"]}" stroke-width="2.2" stroke-dasharray="6,4" marker-end="url(#arr-clay)"/>')
    parts.append(f'<line x1="632" y1="306" x2="334" y2="220" stroke="{PAL["slate"]}" stroke-width="2.2" stroke-dasharray="6,4" marker-end="url(#arr-slate)"/>')
    # Central medallion
    parts.append(f'<circle cx="480" cy="264" r="56" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="2.4"/>')
    parts.append(_txt(480, 253, "DRAMATIC", 11.5, PAL["ochre"], "700", "middle", mono=True))
    parts.append(_txt(480, 270, "IRONY", 14.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(480, 288, "Gifts useless", 10.5, PAL["muted"], "600", "middle"))
    parts.append(_txt(480, 302, "materially!", 10.5, PAL["muted"], "600", "middle"))

    # Down arrows into resolution banner
    parts.append(arrow(183, 392, 340, 424, color=PAL["moss"], marker="arr-moss", width=2))
    parts.append(arrow(777, 392, 620, 424, color=PAL["moss"], marker="arr-moss", width=2))
    parts.append(arrow(480, 320, 480, 422, color=PAL["ochre"], marker="arr", width=2))

    # Bottom climax synthesis card
    parts.append(f'<rect x="86" y="426" width="788" height="84" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2"/>')
    parts.append(_txt(480, 452, "TRUE MAGI WISDOM  —  O. HENRY'S PARADOX", 14, PAL["moss"], "700", "middle"))
    parts.append(_txt(480, 475, "Outwardly 'foolish' because both gifts lost practical utility — yet they are the WISEST of all givers.", 12, PAL["ink"], "600", "middle"))
    parts.append(_txt(480, 496, "Moral: Selfless love & willingness to sacrifice one's dearest possession defines the true spirit of the Magi.", 11.5, PAL["ink2"], "400", "middle"))

    svg = wrap_svg(
        "ENG-1.4",
        "The Gift of the Magi — Duality & Dramatic Irony",
        "Symmetrical sacrifice map illustrating O. Henry's classic situational twist and Magi symbolism",
        "\n  ".join(parts),
    )
    return _item(
        "eng-gift-of-magi-irony",
        "sub-eng",
        "sub-eng-u1",
        "ENG-1.4",
        "The Gift of the Magi — Duality & Irony",
        "Visual duality diagram mapping Della's hair-for-chain and Jim's watch-for-combs sacrifices converging into O. Henry's Magi paradox.",
        ["english", "gift-of-the-magi", "o-henry", "irony", "literature"],
        svg,
    )


def _d04_eng_12_tenses_timeline() -> dict:
    parts = []
    # Top timeline bar
    parts.append(f'<line x1="150" y1="112" x2="914" y2="112" stroke="{PAL["border_strong"]}" stroke-width="2.5" marker-end="url(#arr)"/>')
    col_meta = [
        (144, "PAST  (Before Now)", PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
        (406, "PRESENT  (Now / Habit)", PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
        (668, "FUTURE  (After Now)", PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]),
    ]
    for cx, label, col, bg, bd in col_meta:
        parts.append(f'<circle cx="{cx+127}" cy="112" r="5" fill="{col}"/>')
        parts.append(_pill(cx + 32, 98, 190, 26, label, bg, bd, col, 11))

    aspects = [
        ("SIMPLE", "Fact / Habit"),
        ("CONTINUOUS", "In Progress"),
        ("PERFECT", "Completed"),
        ("PERF. CONT.", "Duration"),
    ]
    cells = [
        # Simple
        [
            ("Simple Past", "S + V2", "She wrote a code."),
            ("Simple Present", "S + V1(s/es)", "She writes code daily."),
            ("Simple Future", "S + will + V1", "She will write code."),
        ],
        # Continuous
        [
            ("Past Continuous", "S + was/were + V-ing", "She was writing code."),
            ("Present Continuous", "S + am/is/are + V-ing", "She is writing code."),
            ("Future Continuous", "S + will be + V-ing", "She will be writing."),
        ],
        # Perfect
        [
            ("Past Perfect", "S + had + V3", "She had written it."),
            ("Present Perfect", "S + has/have + V3", "She has written it."),
            ("Future Perfect", "S + will have + V3", "She will have written."),
        ],
        # Perfect Continuous
        [
            ("Past Perf. Cont.", "S + had been + V-ing", "Had been writing 2h."),
            ("Pres. Perf. Cont.", "S + has/have been + V-ing", "Has been writing 2h."),
            ("Fut. Perf. Cont.", "S + will have been + V-ing", "Will have been writing."),
        ],
    ]

    for r_idx, (asp, asp_sub) in enumerate(aspects):
        ry = 136 + r_idx * 93
        # Aspect row label
        parts.append(f'<rect x="30" y="{ry}" width="106" height="84" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.3"/>')
        parts.append(_txt(83, ry + 38, asp, 10.8, PAL["ink"], "700", "middle", mono=True))
        parts.append(_txt(83, ry + 57, asp_sub, 10.5, PAL["muted"], "400", "middle"))

        for c_idx in range(3):
            cx, _, col, bg, bd = col_meta[c_idx]
            t_name, formula, ex = cells[r_idx][c_idx]
            parts.append(f'<rect x="{cx}" y="{ry}" width="254" height="84" rx="10" fill="{PAL["card"]}" stroke="{bd}" stroke-width="1.4"/>')
            parts.append(_txt(cx + 127, ry + 20, t_name, 12, col, "700", "middle"))
            parts.append(_badge(cx + 14, ry + 29, 226, 22, formula, bg, bd, PAL["ink"], 10.2, mono=True, rx=6))
            parts.append(_txt(cx + 127, ry + 70, ex, 11.2, PAL["ink2"], "400", "middle"))

    svg = wrap_svg(
        "ENG-3.1",
        "Complete 12-Tense Visual Timeline Matrix",
        "Time Axis (Past / Present / Future) x Aspect (Simple / Continuous / Perfect / Perfect Continuous)",
        "\n  ".join(parts),
    )
    return _item(
        "eng-12-tenses-timeline",
        "sub-eng",
        "sub-eng-u3",
        "ENG-3.1",
        "Complete 12-Tense Visual Timeline Matrix",
        "3x4 grid mapping all twelve English tenses with structural formulas and crisp example sentences.",
        ["english", "grammar", "tenses", "timeline", "verbs"],
        svg,
    )


def _d05_eng_modals_ladder() -> dict:
    parts = []
    # Vertical Strength Meter on Left
    parts.append(
        f'<defs><linearGradient id="modgrad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{PAL["brick"]}"/>'
        f'<stop offset="40%" stop-color="{PAL["ochre"]}"/>'
        f'<stop offset="75%" stop-color="{PAL["moss"]}"/>'
        f'<stop offset="100%" stop-color="{PAL["slate"]}"/>'
        f'</linearGradient></defs>'
    )
    parts.append('<rect x="52" y="106" width="20" height="388" rx="10" fill="url(#modgrad)"/>')
    parts.append(_txt(62, 99, "100% STRONG", 9.8, PAL["brick"], "700", "middle", mono=True))
    parts.append(_txt(62, 511, "20% WEAK", 9.8, PAL["slate"], "700", "middle", mono=True))

    # 5 Rungs of the Modal Strength Ladder
    rungs = [
        (
            "95–100%", "must  /  have to",
            "Strong Obligation & Logical Certainty",
            "Ex: Students must carry ID cards.  |  He must be the topper.",
            PAL["brick"], PAL["brick_bg"], "#E4B2AE"
        ),
        (
            "75–85%", "should  /  ought to",
            "Moral Duty, Advice & Expectation",
            "Ex: You should revise daily.  |  We ought to respect elders.",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
        (
            "60–75%", "will  /  would",
            "Determination & Polite Requests",
            "Ex: I will finish tonight.  |  Would you please explain?",
            PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
        (
            "45–60%", "can  /  could",
            "Ability & Informal/Polite Permission",
            "Ex: She can code in C.  |  Could I borrow your notes?",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            "20–40%", "may  /  might",
            "Formal Permission & Weak Possibility",
            "Ex: May I come in, Sir?  |  It might rain this evening.",
            PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
    ]

    for i, (pct, modals, fn, ex, col, bg, bd) in enumerate(rungs):
        ry = 104 + i * 80
        # Tick line from gradient bar to card
        parts.append(f'<line x1="72" y1="{ry+34}" x2="94" y2="{ry+34}" stroke="{col}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="94" cy="{ry+34}" r="4" fill="{col}"/>')
        # Card
        parts.append(f'<rect x="104" y="{ry}" width="554" height="68" rx="12" fill="{PAL["card"]}" stroke="{bd}" stroke-width="1.6"/>')
        parts.append(_badge(116, ry + 12, 68, 22, pct, bg, bd, col, 10.5))
        parts.append(_txt(194, ry + 28, modals, 13.8, col, "700", mono=True))
        parts.append(_txt(384, ry + 27, fn, 11.2, PAL["ink"], "700"))
        parts.append(_txt(118, ry + 53, ex, 11.2, PAL["ink2"], "400"))

    # Right sidebar: Golden Grammar Rules for Modals
    parts.append(f'<rect x="678" y="104" width="248" height="390" rx="14" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    parts.append(_pill(708, 120, 188, 26, "4 GOLDEN MODAL RULES", PAL["moss"], PAL["moss"], "#FFFFFF", 10.8))

    rules = [
        ("1. Bare Infinitive (V1)", "Always Modal + V1 (no 'to'):", "She can swim. (NOT to swim)"),
        ("2. No -s / -ed / -ing", "Never inflects for 3rd person:", "He must go. (NOT musts)"),
        ("3. Direct Negation", "Add 'not' directly — no 'do':", "You must not cheat."),
        ("4. Semi-Modals Exception", "Need, Dare, Used to, Ought to:", "Uses 'to' (ought to study)."),
    ]
    for j, (rt, r1, r2) in enumerate(rules):
        by = 162 + j * 80
        parts.append(f'<rect x="692" y="{by}" width="220" height="68" rx="10" fill="{PAL["card"]}" stroke="{PAL["border"]}" stroke-width="1.2"/>')
        parts.append(_txt(704, by + 20, rt, 11.8, PAL["moss"], "700"))
        parts.append(_txt(704, by + 39, r1, 10.8, PAL["ink2"], "400"))
        parts.append(_txt(704, by + 57, r2, 10.5, PAL["clay"], "700", mono=True))

    svg = wrap_svg(
        "ENG-3.2",
        "Modal Verbs — Certainty, Permission & Obligation Ladder",
        "Strength hierarchy from absolute obligation (must) down to remote possibility (might) with usage rules",
        "\n  ".join(parts),
    )
    return _item(
        "eng-modals-ladder",
        "sub-eng",
        "sub-eng-u3",
        "ENG-3.2",
        "Modal Verbs Strength Ladder",
        "Hierarchical strength ladder of English modal auxiliaries (must/have to, should/ought to, will/would, can/could, may/might) plus four invariant syntax rules.",
        ["english", "grammar", "modals", "obligation", "certainty"],
        svg,
    )


def _d06_eng_concord_flowchart() -> dict:
    parts = []
    # Top Start Oval
    parts.append(oval(480, 114, 155, 20, "START: Identify the True Subject", PAL["moss_bg"], PAL["moss"], PAL["moss"]))
    parts.append(arrow(480, 134, 480, 156, color=PAL["ink2"], marker="arr"))

    # Horizontal distribution bus at y=158
    parts.append(f'<line x1="115" y1="158" x2="845" y2="158" stroke="{PAL["ink2"]}" stroke-width="2"/>')

    # 5 vertical decision branches cleanly laid out side-by-side (width 168 each, 14px gap)
    branches = [
        (
            115, "Each / Every\nNeither / One of",
            "SINGULAR VERB", "Always singular!",
            "Each boy plays well.", "One of my friends IS...",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            297, "Either..or\nNeither..nor",
            "PROXIMITY RULE", "Match nearest subj.",
            "Neither Ram nor his", "friends WERE late.",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
        (
            480, "as well as /\nalong with",
            "FIRST-SUBJECT", "Ignore 2nd phrase",
            "The captain, as well", "as players, IS fit.",
            PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
        (
            663, "Collective\nNoun (Jury)",
            "UNIT vs SPLIT", "1 unit=Sg; Split=Pl",
            "Jury IS unanimous.", "Jury ARE divided.",
            PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
        (
            845, "Two Subjects\nwith 'and'",
            "PLURAL (Mostly)", "1 idea -> Singular",
            "Riya & Raj ARE here.", "Bread & butter IS...",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
    ]

    for cx, qtxt, rule, sub, ex1, ex2, col, bg, bd in branches:
        # Stem from bus to diamond
        parts.append(arrow(cx, 158, cx, 180, color=col, marker="arr"))
        # Decision Diamond
        parts.append(diamond(cx, 224, 78, 42, qtxt, fill=bg, stroke=col))
        # Arrow down to Rule Box
        parts.append(arrow(cx, 266, cx, 298, color=col, marker="arr"))
        # Rule Action Box
        bx = cx - 80
        parts.append(f'<rect x="{bx}" y="300" width="160" height="72" rx="10" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<rect x="{bx}" y="300" width="160" height="24" rx="9" fill="{bg}"/>')
        parts.append(_txt(cx, 316, rule, 10.8, col, "700", "middle", mono=True))
        parts.append(_txt(cx, 344, sub, 11.2, PAL["ink"], "700", "middle"))
        parts.append(_txt(cx, 362, "Check tense match", 10, PAL["muted"], "400", "middle"))
        # Arrow down to Example Card
        parts.append(arrow(cx, 372, cx, 396, color=PAL["ink2"], marker="arr"))
        parts.append(f'<rect x="{bx}" y="398" width="160" height="58" rx="9" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.2"/>')
        parts.append(_txt(cx, 421, ex1, 10.8, PAL["ink"], "600", "middle"))
        parts.append(_txt(cx, 442, ex2, 10.8, col, "700", "middle"))

    # Bottom quick-check reminder
    parts.append(
        f'<rect x="35" y="472" width="890" height="42" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}" stroke-width="1.3"/>'
        + _txt(480, 497, "EXAM TRAP:  Distance / Money / Time as 1 unit -> SINGULAR  ('Ten km IS far'; 'News IS true'; 'Maths IS fun').", 11.2, PAL["ink"], "600", "middle")
    )

    svg = wrap_svg(
        "ENG-3.3",
        "Subject–Verb Concord — Decision Flowchart",
        "Step-by-step agreement rules for indefinite pronouns, correlatives, parenthetical phrases & collective nouns",
        "\n  ".join(parts),
    )
    return _item(
        "eng-concord-flowchart",
        "sub-eng",
        "sub-eng-u3",
        "ENG-3.3",
        "Subject–Verb Concord Flowchart",
        "Decision flowchart covering the five high-frequency subject-verb agreement rules: Each/Every, Either..or proximity, as well as first-subject, collective nouns, and compound 'and' subjects.",
        ["english", "grammar", "concord", "subject-verb-agreement", "flowchart"],
        svg,
    )


def _d07_eng_verbs_taxonomy() -> dict:
    parts = []
    # Root node
    parts.append(rect_box(350, 96, 260, 44, "ENGLISH VERBS", "Action • State • Helping • Forms", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=14))
    # Connector bus
    parts.append(f'<line x1="480" y1="140" x2="480" y2="162" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(f'<line x1="168" y1="162" x2="782" y2="162" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(arrow(168, 162, 168, 184, color=PAL["moss"], marker="arr-moss"))
    parts.append(arrow(474, 162, 474, 184, color=PAL["clay"], marker="arr-clay"))
    parts.append(arrow(782, 162, 782, 184, color=PAL["slate"], marker="arr-slate"))

    # PILLAR 1: MAIN VERBS (x=34..302)
    parts.append(rect_box(34, 186, 268, 46, "1. Main (Lexical) Verbs", "Carry core action / state meaning", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=13))
    parts.append(arrow(100, 232, 100, 260, color=PAL["moss"], marker="arr-moss"))
    parts.append(arrow(236, 232, 236, 260, color=PAL["moss"], marker="arr-moss"))
    parts.append(f'<rect x="34" y="262" width="128" height="122" rx="10" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}" stroke-width="1.5"/>')
    parts.append(_txt(98, 284, "Transitive", 12.5, PAL["moss"], "700", "middle"))
    parts.append(_txt(98, 304, "Needs Direct", 11, PAL["ink2"], "400", "middle"))
    parts.append(_txt(98, 320, "Object (What?)", 11, PAL["ink2"], "400", "middle"))
    parts.append(_badge(44, 336, 108, 36, "She kicked\nthe ball.", PAL["moss_bg"], PAL["moss_bd"], PAL["ink"], 10))
    # Replace newline badge with two crisp lines
    parts.pop()
    parts.append(f'<rect x="44" y="334" width="108" height="38" rx="7" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}"/>')
    parts.append(_txt(98, 350, "She kicked", 10.5, PAL["ink"], "600", "middle", mono=True))
    parts.append(_txt(98, 365, "the ball.", 10.5, PAL["moss"], "700", "middle", mono=True))

    parts.append(f'<rect x="174" y="262" width="128" height="122" rx="10" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}" stroke-width="1.5"/>')
    parts.append(_txt(238, 284, "Intransitive", 12.5, PAL["moss"], "700", "middle"))
    parts.append(_txt(238, 304, "Complete alone;", 11, PAL["ink2"], "400", "middle"))
    parts.append(_txt(238, 320, "No Object", 11, PAL["ink2"], "400", "middle"))
    parts.append(f'<rect x="184" y="334" width="108" height="38" rx="7" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}"/>')
    parts.append(_txt(238, 350, "The baby", 10.5, PAL["ink"], "600", "middle", mono=True))
    parts.append(_txt(238, 365, "slept soundly.", 10.5, PAL["moss"], "700", "middle", mono=True))

    # Regular vs Irregular mini box under Pillar 1
    parts.append(rect_box(34, 400, 268, 108, "Regular vs Irregular Forms", "", fill=PAL["rail"], stroke=PAL["border_strong"], title_size=12))
    parts.pop()
    parts.append(f'<rect x="34" y="400" width="268" height="108" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.3"/>')
    parts.append(_txt(168, 422, "Morphology: Regular vs Irregular", 11.8, PAL["ink"], "700", "middle"))
    parts.append(_txt(168, 446, "Regular (-ed): walk -> walked -> walked", 10.8, PAL["ink2"], "400", "middle", mono=True))
    parts.append(_txt(168, 468, "Irregular: go -> went -> gone", 10.8, PAL["moss"], "700", "middle", mono=True))
    parts.append(_txt(168, 492, "Linking: be, seem, become, appear", 10.8, PAL["muted"], "600", "middle"))

    # PILLAR 2: AUXILIARY VERBS (x=340..608)
    parts.append(rect_box(340, 186, 268, 46, "2. Auxiliary (Helping) Verbs", "Build tense, voice, mood & questions", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=13))
    parts.append(arrow(406, 232, 406, 260, color=PAL["clay"], marker="arr-clay"))
    parts.append(arrow(542, 232, 542, 260, color=PAL["clay"], marker="arr-clay"))

    parts.append(f'<rect x="340" y="262" width="128" height="246" rx="10" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.5"/>')
    parts.append(_txt(404, 286, "Primary Aux", 12.5, PAL["clay"], "700", "middle"))
    parts.append(_txt(404, 305, "(Change w/ subj)", 10.2, PAL["muted"], "400", "middle"))
    prim = [
        ("BE", "am, is, are", "was, were"),
        ("HAVE", "has, have", "had"),
        ("DO", "do, does", "did"),
    ]
    for idx, (hd, p1, p2) in enumerate(prim):
        py = 318 + idx * 60
        parts.append(f'<rect x="350" y="{py}" width="108" height="50" rx="8" fill="{PAL["clay_bg"]}" stroke="{PAL["clay_bd"]}"/>')
        parts.append(_txt(404, py + 17, hd, 11.2, PAL["clay"], "700", "middle", mono=True))
        parts.append(_txt(404, py + 32, p1, 10, PAL["ink"], "600", "middle", mono=True))
        parts.append(_txt(404, py + 45, p2, 10, PAL["muted"], "400", "middle", mono=True))

    parts.append(f'<rect x="480" y="262" width="128" height="246" rx="10" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.5"/>')
    parts.append(_txt(544, 286, "Modal Aux", 12.5, PAL["clay"], "700", "middle"))
    parts.append(_txt(544, 305, "(Invariant + V1)", 10.2, PAL["muted"], "400", "middle"))
    mods = ["can / could", "may / might", "shall / should", "will / would", "must / ought to", "need / dare"]
    for idx, m in enumerate(mods):
        py = 320 + idx * 30
        parts.append(_badge(490, py, 108, 22, m, PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], 10))

    # PILLAR 3: FINITE vs NON-FINITE (x=646..924)
    parts.append(rect_box(646, 186, 278, 46, "3. Finite vs Non-Finite", "Grammar form & clause limitation", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=13))
    parts.append(arrow(785, 232, 785, 256, color=PAL["slate"], marker="arr-slate"))

    # Finite box
    parts.append(f'<rect x="646" y="258" width="278" height="62" rx="10" fill="{PAL["card"]}" stroke="{PAL["slate"]}" stroke-width="1.6"/>')
    parts.append(_txt(785, 279, "FINITE VERB (Bound to Subject & Tense)", 11.2, PAL["slate"], "700", "middle"))
    parts.append(_txt(785, 300, "He RUNS fast.  /  They RAN fast.", 11, PAL["ink"], "600", "middle", mono=True))

    # Non-Finite group box
    parts.append(f'<rect x="646" y="332" width="278" height="176" rx="10" fill="{PAL["slate_bg"]}" stroke="{PAL["slate_bd"]}" stroke-width="1.5"/>')
    parts.append(_txt(785, 354, "NON-FINITE VERBS (No Tense / Number)", 11.2, PAL["slate"], "700", "middle"))
    nf = [
        ("Infinitive", "to + V1", "I like to read."),
        ("Gerund", "V-ing (Noun)", "Swimming is healthy."),
        ("Participle", "V-ing / V3 (Adj)", "A broken glass."),
    ]
    for idx, (nm, fm, ex) in enumerate(nf):
        ny = 366 + idx * 45
        parts.append(f'<rect x="658" y="{ny}" width="254" height="37" rx="8" fill="{PAL["card"]}" stroke="{PAL["slate_bd"]}"/>')
        parts.append(_txt(668, ny + 16, nm, 11.2, PAL["slate"], "700"))
        parts.append(_badge(744, ny + 4, 84, 18, fm, PAL["rail"], PAL["border_strong"], PAL["ink"], 9.5))
        parts.append(_txt(668, ny + 31, ex, 10.5, PAL["ink2"], "400"))

    svg = wrap_svg(
        "ENG-3.4",
        "English Verbs — Complete Classification Tree",
        "Three-pillar taxonomy: Main (Transitive/Intransitive), Auxiliary (Primary/Modals), and Finite vs Non-Finite",
        "\n  ".join(parts),
    )
    return _item(
        "eng-verbs-taxonomy",
        "sub-eng",
        "sub-eng-u3",
        "ENG-3.4",
        "Verbs Classification Tree",
        "Complete taxonomy tree categorizing English verbs into Main (Transitive, Intransitive), Auxiliary (Primary be/have/do and Modals), and Finite vs Non-Finite (Infinitive, Gerund, Participle).",
        ["english", "grammar", "verbs", "finite", "non-finite", "auxiliary"],
        svg,
    )


def _d08_eng_punctuation_map() -> dict:
    parts = []
    cards = [
        (
            ",", "Comma", "Lists, clauses & pauses",
            "After lab, we coded C.",
            "Pitfall: Comma splice!",
            "Use ';' between full clauses",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            ";", "Semicolon", "Joins 2 independent clauses",
            "I studied; I passed easily.",
            "Pitfall: Not before 'and'!",
            "No capital after ';' (mostly)",
            PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
        (
            ":", "Colon", "Introduces list / explanation",
            "Bring two items: pen, ID.",
            "Pitfall: Not after a verb!",
            "Wrong: 'Items are: pen'",
            PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
        (
            "—", "Em Dash", "Sudden break or emphasis",
            "One goal — perfection.",
            "Pitfall: Confusing with '-'",
            "Hyphen joins words (well-lit)",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
        (
            "'", "Apostrophe", "Possession & contractions",
            "Riya's book  |  don't",
            "Pitfall: its vs it's!",
            "it's = it is; its = belonging",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
        (
            '""', "Quotation", "Direct speech & short titles",
            'She said, "Code cleanly."',
            "Pitfall: Missing comma!",
            "Place comma before quote",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            "?", "Question Mark", "Direct interrogatives only",
            "Where is the lab?",
            "Pitfall: Indirect questions!",
            "Wrong: 'Ask where it is?'",
            PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
        (
            "!", "Exclamation", "Strong emotion / command",
            "What a brilliant proof!",
            "Pitfall: Overuse in essays!",
            "Avoid in formal reports",
            PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
    ]

    for idx, (sym, name, usage, ex, pit1, pit2, col, bg, bd) in enumerate(cards):
        row = idx // 4
        c = idx % 4
        x = 34 + c * 226
        y = 102 + row * 206
        w, h = 212, 192

        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PAL["card"]}" stroke="{bd}" stroke-width="1.6"/>')
        # Symbol medallion
        parts.append(f'<rect x="{x+12}" y="{y+12}" width="48" height="44" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
        parts.append(_txt(x + 36, y + 43, sym, 24, col, "700", "middle", mono=True))
        # Name & Usage
        parts.append(_txt(x + 70, y + 31, name, 14, PAL["ink"], "700"))
        parts.append(_txt(x + 70, y + 49, usage[:22], 10.2, PAL["muted"], "600"))
        # Example box
        parts.append(f'<rect x="{x+12}" y="{y+68}" width="188" height="44" rx="8" fill="{PAL["rail"]}" stroke="{PAL["border"]}"/>')
        parts.append(_txt(x + 20, y + 84, "USAGE EXAMPLE", 8.8, PAL["muted"], "700", mono=True))
        parts.append(_txt(x + 20, y + 102, ex, 11.2, PAL["ink"], "600"))
        # Pitfall strip
        parts.append(f'<rect x="{x+12}" y="{y+124}" width="188" height="54" rx="8" fill="{PAL["brick_bg"]}" stroke="#E7BFBC"/>')
        parts.append(_txt(x + 20, y + 144, pit1, 10.8, PAL["brick"], "700"))
        parts.append(_txt(x + 20, y + 165, pit2, 10.4, PAL["ink2"], "400"))

    svg = wrap_svg(
        "ENG-3.5",
        "Visual Punctuation Quick-Reference Map",
        "Eight essential exam marks ( ,  ;  :  —  '  \"  ?  ! ) with correct usage examples and classic pitfalls",
        "\n  ".join(parts),
    )
    return _item(
        "eng-punctuation-map",
        "sub-eng",
        "sub-eng-u3",
        "ENG-3.5",
        "Punctuation Quick-Reference Map",
        "Eight-card visual guide detailing exact usage and common exam pitfalls for comma, semicolon, colon, em dash, apostrophe, quotation marks, question mark, and exclamation mark.",
        ["english", "grammar", "punctuation", "writing", "exam-tips"],
        svg,
    )


# =============================================================================
# ENVIRONMENTAL SCIENCE (sub-evs, 6 diagrams)
# =============================================================================

def _d09_evs_multidisciplinary_wheel() -> dict:
    parts = []
    cx, cy = 480, 306

    # Decorative subtle orbital rings
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="285" ry="178" fill="none" stroke="{PAL["border"]}" stroke-width="1.4" stroke-dasharray="6,5"/>')
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="145" ry="110" fill="none" stroke="{PAL["moss_bd"]}" stroke-width="1.2" opacity="0.65"/>')

    # 7 explicitly positioned discipline cards (guaranteed zero overlap)
    nodes = [
        ("Biology & Ecology", "Ecosystems, flora, fauna", "& biodiversity conservation", 386, 98, 188, 66, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
        ("Chemistry", "Pollution chemistry, pH,", "acid rain & water testing", 68, 166, 196, 66, PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]),
        ("Engineering & Tech", "Clean energy, STP waste", "treatment & green design", 696, 166, 196, 66, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
        ("Geology & Earth Sci", "Lithosphere, soil, rock", "cycles & mineral limits", 40, 294, 196, 66, PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]),
        ("Economics", "Resource valuation, carbon", "credits & green GDP", 724, 294, 196, 66, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
        ("Environmental Law", "EPA 1986, Wildlife Act,", "EIA & global treaties", 142, 424, 208, 66, PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]),
        ("Sociology & Ethics", "Public awareness, tribal", "rights & eco-justice", 610, 424, 208, 66, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
    ]

    # Spokes drawn FIRST (behind hub & cards)
    for _, _, _, nx, ny, nw, nh, col, _, _ in nodes:
        tx, ty = nx + nw / 2, ny + nh / 2
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{tx}" y2="{ty}" stroke="{col}" stroke-width="2.2" opacity="0.7"/>')

    # Central Hub
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="82" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2.6"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="72" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}" stroke-width="1.2"/>')
    parts.append(_txt(cx, cy - 16, "ENVIRONMENTAL", 12, PAL["moss"], "700", "middle", mono=True))
    parts.append(_txt(cx, cy + 4, "STUDIES", 16, PAL["ink"], "700", "middle"))
    parts.append(_txt(cx, cy + 25, "Holistic Synthesis", 11, PAL["muted"], "600", "middle"))
    parts.append(_txt(cx, cy + 42, "7 Core Disciplines", 10, PAL["moss"], "700", "middle", mono=True))

    # Discipline Cards
    for title, s1, s2, nx, ny, nw, nh, col, bg, bd in nodes:
        parts.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="12" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.7"/>')
        parts.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="22" rx="10" fill="{bg}"/>')
        parts.append(_txt(nx + nw / 2, ny + 15, title, 11.5, col, "700", "middle"))
        parts.append(_txt(nx + nw / 2, ny + 39, s1, 10.8, PAL["ink2"], "500", "middle"))
        parts.append(_txt(nx + nw / 2, ny + 55, s2, 10.8, PAL["muted"], "400", "middle"))

    # Bottom bridge pill
    parts.append(_pill(362, 466, 236, 26, "Goal: Sustainable Development", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], 10.8))

    svg = wrap_svg(
        "EVS-1.1",
        "Multidisciplinary Nature of Environmental Studies",
        "Radial synthesis uniting Life Sciences, Physical Sciences, Engineering, Economics, Law & Sociology",
        "\n  ".join(parts),
    )
    return _item(
        "evs-multidisciplinary-wheel",
        "sub-evs",
        "sub-evs-u1",
        "EVS-1.1",
        "Multidisciplinary Wheel of Environmental Studies",
        "Radial diagram showing how Environmental Studies integrates Biology, Chemistry, Geology, Engineering, Economics, Law, and Sociology.",
        ["evs", "multidisciplinary", "sustainability", "unit-1"],
        svg,
    )


def _d10_evs_ecological_pyramids() -> dict:
    parts = []

    # PANEL 1 (Left, wider): PYRAMID OF ENERGY — ALWAYS UPRIGHT
    parts.append(f'<rect x="30" y="98" width="388" height="412" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(_txt(224, 124, "1. PYRAMID OF ENERGY", 13.5, PAL["moss"], "700", "middle"))
    parts.append(_pill(116, 134, 216, 22, "ALWAYS UPRIGHT (10% LAW)", PAL["moss"], PAL["moss"], "#FFFFFF", 10))

    # 4 stacked trapezoids centered at x=196
    e_tiers = [
        (170, 56, 104, "Tertiary (Apex)", "10 kcal", PAL["brick_bg"], PAL["brick"]),
        (232, 104, 166, "Secondary Carnivores", "100 kcal", PAL["clay_bg"], PAL["clay"]),
        (294, 166, 230, "Primary Herbivores", "1,000 kcal", PAL["ochre_bg"], PAL["ochre"]),
        (356, 230, 296, "Producers (Autotrophs)", "10,000 kcal", PAL["card"], PAL["moss"]),
    ]
    pcx = 192
    for ty, w_top, w_bot, lbl, kcal, fill, stroke in e_tiers:
        h = 56
        pts = f"{pcx-w_top/2},{ty} {pcx+w_top/2},{ty} {pcx+w_bot/2},{ty+h} {pcx-w_bot/2},{ty+h}"
        parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>')
        parts.append(_txt(pcx, ty + 24, kcal, 12, stroke, "700", "middle", mono=True))
        parts.append(_txt(pcx, ty + 43, lbl, 10.5, PAL["ink"], "600", "middle"))

    # Heat loss arrows on right edge of energy pyramid
    for ay in (344, 282, 220):
        parts.append(arrow(pcx + 92, ay + 12, pcx + 150, ay - 4, color=PAL["clay"], marker="arr-clay", dashed=True, width=1.6))
    parts.append(_txt(368, 212, "90% Lost", 10.5, PAL["clay"], "700", "middle", mono=True))
    parts.append(_txt(368, 228, "as Heat", 10.5, PAL["clay"], "600", "middle"))
    parts.append(_txt(368, 278, "Only 10%", 10.5, PAL["moss"], "700", "middle", mono=True))
    parts.append(_txt(368, 294, "Transfers", 10.5, PAL["moss"], "600", "middle"))

    # Lindeman Law callout
    parts.append(f'<rect x="46" y="426" width="356" height="70" rx="10" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}"/>')
    parts.append(_txt(224, 448, "Lindeman's 10% Law (1942)", 12, PAL["moss"], "700", "middle"))
    parts.append(_txt(224, 468, "Unidirectional energy flow obeys 2nd Law of Thermodynamics;", 10.8, PAL["ink2"], "400", "middle"))
    parts.append(_txt(224, 485, "hence Energy Pyramid can NEVER be inverted.", 10.8, PAL["ink"], "700", "middle"))

    # PANEL 2 (Center): PYRAMID OF BIOMASS
    parts.append(f'<rect x="434" y="98" width="242" height="412" rx="14" fill="{PAL["card"]}" stroke="{PAL["ochre"]}" stroke-width="1.6"/>')
    parts.append(_txt(555, 124, "2. PYRAMID OF BIOMASS", 12.8, PAL["ochre"], "700", "middle"))
    parts.append(_txt(555, 143, "Dry organic weight (g/m^2)", 10.5, PAL["muted"], "400", "middle"))

    # Upright sub-box (Forest/Grassland)
    parts.append(f'<rect x="448" y="156" width="214" height="162" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
    parts.append(_txt(555, 175, "UPRIGHT: Terrestrial / Forest", 10.8, PAL["moss"], "700", "middle"))
    parts.append(f'<polygon points="555,188 618,284 492,284" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.6"/>')
    parts.append(f'<line x1="534" y1="220" x2="576" y2="220" stroke="{PAL["moss"]}" stroke-width="1.2"/>')
    parts.append(f'<line x1="513" y1="252" x2="597" y2="252" stroke="{PAL["moss"]}" stroke-width="1.2"/>')
    parts.append(_txt(555, 214, "Lion", 9.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(555, 242, "Deer", 10, PAL["ink"], "700", "middle"))
    parts.append(_txt(555, 274, "Trees / Grass", 10.5, PAL["moss"], "700", "middle"))
    parts.append(_txt(555, 306, "Heavy plant base > consumers", 10.2, PAL["ink2"], "500", "middle"))

    # Inverted sub-box (Aquatic / Pond)
    parts.append(f'<rect x="448" y="330" width="214" height="166" rx="10" fill="{PAL["slate_bg"]}" stroke="{PAL["slate_bd"]}"/>')
    parts.append(_txt(555, 349, "INVERTED: Pond / Ocean", 10.8, PAL["slate"], "700", "middle"))
    parts.append(f'<polygon points="492,364 618,364 555,456" fill="{PAL["card"]}" stroke="{PAL["slate"]}" stroke-width="1.6"/>')
    parts.append(f'<line x1="513" y1="395" x2="597" y2="395" stroke="{PAL["slate"]}" stroke-width="1.2"/>')
    parts.append(f'<line x1="534" y1="426" x2="576" y2="426" stroke="{PAL["slate"]}" stroke-width="1.2"/>')
    parts.append(_txt(555, 384, "Large Fish", 10.5, PAL["slate"], "700", "middle"))
    parts.append(_txt(555, 415, "Zooplankton", 9.8, PAL["ink"], "700", "middle"))
    parts.append(_txt(555, 444, "Algae", 9.2, PAL["moss"], "700", "middle"))
    parts.append(_txt(555, 480, "Fast-reproducing tiny phytoplankton", 10, PAL["ink2"], "500", "middle"))

    # PANEL 3 (Right): PYRAMID OF NUMBERS
    parts.append(f'<rect x="690" y="98" width="240" height="412" rx="14" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="1.6"/>')
    parts.append(_txt(810, 124, "3. PYRAMID OF NUMBERS", 12.8, PAL["clay"], "700", "middle"))
    parts.append(_txt(810, 143, "Count of organisms / level", 10.5, PAL["muted"], "400", "middle"))

    # Upright (Grassland)
    parts.append(f'<rect x="704" y="156" width="212" height="162" rx="10" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}"/>')
    parts.append(_txt(810, 175, "UPRIGHT: Grassland", 10.8, PAL["moss"], "700", "middle"))
    parts.append(f'<polygon points="810,188 872,284 748,284" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.6"/>')
    parts.append(f'<line x1="789" y1="220" x2="831" y2="220" stroke="{PAL["moss"]}" stroke-width="1.2"/>')
    parts.append(f'<line x1="768" y1="252" x2="852" y2="252" stroke="{PAL["moss"]}" stroke-width="1.2"/>')
    parts.append(_txt(810, 214, "1 Hawk", 9.2, PAL["ink"], "700", "middle"))
    parts.append(_txt(810, 242, "100 Mice", 10, PAL["ink"], "700", "middle"))
    parts.append(_txt(810, 274, "10^6 Grasses", 10.2, PAL["moss"], "700", "middle"))
    parts.append(_txt(810, 306, "Count drops at higher levels", 10.2, PAL["ink2"], "500", "middle"))

    # Inverted (Parasitic / Single Tree)
    parts.append(f'<rect x="704" y="330" width="212" height="166" rx="10" fill="{PAL["clay_bg"]}" stroke="{PAL["clay_bd"]}"/>')
    parts.append(_txt(810, 349, "INVERTED: Parasitic Tree", 10.8, PAL["clay"], "700", "middle"))
    parts.append(f'<polygon points="748,364 872,364 810,456" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="1.6"/>')
    parts.append(f'<line x1="769" y1="395" x2="851" y2="395" stroke="{PAL["clay"]}" stroke-width="1.2"/>')
    parts.append(f'<line x1="790" y1="426" x2="830" y2="426" stroke="{PAL["clay"]}" stroke-width="1.2"/>')
    parts.append(_txt(810, 384, "10^4 Parasites", 10.2, PAL["clay"], "700", "middle"))
    parts.append(_txt(810, 415, "50 Birds", 10, PAL["ink"], "700", "middle"))
    parts.append(_txt(810, 444, "1 Tree", 9.2, PAL["moss"], "700", "middle"))
    parts.append(_txt(810, 480, "Single oak supports thousands", 10.2, PAL["ink2"], "500", "middle"))

    svg = wrap_svg(
        "EVS-2.1",
        "Ecological Pyramids — Energy, Biomass & Numbers",
        "Lindeman's 10% Law (Energy always upright) contrasted against Upright & Inverted Biomass and Number pyramids",
        "\n  ".join(parts),
    )
    return _item(
        "evs-ecological-pyramids",
        "sub-evs",
        "sub-evs-u2",
        "EVS-2.1",
        "Ecological Pyramids Comparison",
        "Comparison of the always-upright Pyramid of Energy (10,000 -> 1,000 -> 100 -> 10 kcal) against upright and inverted Biomass and Number pyramids.",
        ["evs", "ecological-pyramids", "lindeman", "energy-flow", "ecosystem"],
        svg,
    )


def _d11_evs_food_web_cycles() -> dict:
    parts = []

    # LEFT HALF: INTERLINKED TERRESTRIAL-AQUATIC FOOD WEB (x=30..470)
    parts.append(f'<rect x="30" y="96" width="440" height="416" rx="14" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.7"/>')
    parts.append(_pill(110, 108, 280, 24, "TERRESTRIAL–AQUATIC FOOD WEB", PAL["moss"], PAL["moss"], "#FFFFFF", 10.5))

    # Apex predator
    parts.append(rect_box(185, 146, 130, 38, "Hawk / Eagle", "Apex Predator", fill=PAL["brick_bg"], stroke=PAL["brick"], title_color=PAL["brick"], title_size=12))
    # Secondary consumers
    parts.append(rect_box(54, 224, 122, 42, "Snake / Fox", "Terrestrial Carn.", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=11.5))
    parts.append(rect_box(324, 224, 122, 42, "Large Fish", "Aquatic Carn.", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=11.5))
    # Primary consumers
    parts.append(rect_box(54, 306, 122, 42, "Rabbit / Insect", "Grazing Herb.", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=11.5))
    parts.append(rect_box(192, 306, 116, 42, "Frog", "Amphibian Link", fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=11.5))
    parts.append(rect_box(324, 306, 122, 42, "Zooplankton", "Aquatic Herb.", fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=11.5))
    # Producers
    parts.append(rect_box(54, 388, 178, 42, "Grass & Shrubs", "Terrestrial Producers", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=11.5))
    parts.append(rect_box(268, 388, 178, 42, "Algae & Phytoplankton", "Aquatic Producers", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=11.5))
    # Decomposers bar at bottom
    parts.append(rect_box(54, 454, 392, 42, "DECOMPOSERS: Bacteria & Fungi", "Recycle dead organic matter back to soil & water", fill=PAL["rail"], stroke=PAL["border_strong"], title_color=PAL["ink"], title_size=11.5))

    # Food web arrows (bottom-up energy flow)
    web_edges = [
        (115, 388, 115, 350),
        (165, 388, 232, 350),
        (385, 388, 385, 350),
        (115, 306, 115, 268),
        (250, 306, 155, 268),
        (250, 306, 355, 268),
        (385, 306, 385, 268),
        (115, 224, 215, 186),
        (385, 224, 285, 186),
        (250, 306, 250, 186),
    ]
    for x1, y1, x2, y2 in web_edges:
        parts.append(arrow(x1, y1, x2, y2, color=PAL["moss"], marker="arr-moss", width=1.6))
    # Nutrient recycle dashed arrows
    parts.append(arrow(140, 454, 140, 432, color=PAL["ochre"], marker="arr", dashed=True, width=1.5))
    parts.append(arrow(356, 454, 356, 432, color=PAL["ochre"], marker="arr", dashed=True, width=1.5))

    # RIGHT HALF: BIOGEOCHEMICAL CYCLES (x=488..930)
    # TOP RIGHT: CARBON CYCLE (y=96..294)
    parts.append(f'<rect x="488" y="96" width="442" height="198" rx="14" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.6"/>')
    parts.append(_pill(604, 106, 210, 22, "CARBON CYCLE (CO2 LOOP)", PAL["ochre"], PAL["ochre"], "#FFFFFF", 10.2))

    parts.append(rect_box(636, 138, 146, 36, "Atmospheric CO2", "", fill=PAL["card"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=11.5))
    parts.append(rect_box(504, 200, 138, 38, "Photosynthesis", "Plants fix CO2", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=11))
    parts.append(rect_box(776, 200, 138, 38, "Respiration &", "Combustion", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=11))
    parts.append(rect_box(620, 250, 178, 34, "Fossil Fuels & Oceans", "", fill=PAL["card"], stroke=PAL["border_strong"], title_color=PAL["ink"], title_size=11))

    parts.append(arrow(636, 162, 574, 198, color=PAL["moss"], marker="arr-moss", width=1.7))
    parts.append(arrow(574, 238, 620, 264, color=PAL["ink2"], marker="arr", width=1.6))
    parts.append(arrow(798, 264, 845, 240, color=PAL["clay"], marker="arr-clay", width=1.7))
    parts.append(arrow(845, 200, 784, 162, color=PAL["clay"], marker="arr-clay", width=1.7))

    # BOTTOM RIGHT: NITROGEN CYCLE (y=308..512)
    parts.append(f'<rect x="488" y="308" width="442" height="204" rx="14" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.6"/>')
    parts.append(_pill(598, 318, 222, 22, "NITROGEN CYCLE (N2 -> NO3)", PAL["slate"], PAL["slate"], "#FFFFFF", 10.2))

    parts.append(rect_box(634, 348, 150, 36, "Atmospheric N2 (78%)", "", fill=PAL["card"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=11.2))
    parts.append(rect_box(504, 404, 142, 42, "N2 Fixation", "Rhizobium / Lightning", fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=11))
    parts.append(rect_box(774, 404, 142, 42, "Denitrification", "Pseudomonas -> N2", fill=PAL["clay_bg"], stroke=PAL["clay"], title_color=PAL["clay"], title_size=11))
    parts.append(rect_box(588, 464, 244, 36, "NH3 -> Nitrates -> Plants -> Decay", "", fill=PAL["card"], stroke=PAL["slate_bd"], title_color=PAL["ink"], title_size=10.8, mono=True))

    parts.append(arrow(634, 372, 575, 402, color=PAL["moss"], marker="arr-moss", width=1.7))
    parts.append(arrow(575, 446, 616, 464, color=PAL["slate"], marker="arr-slate", width=1.6))
    parts.append(arrow(804, 464, 844, 448, color=PAL["clay"], marker="arr-clay", width=1.6))
    parts.append(arrow(844, 404, 786, 372, color=PAL["clay"], marker="arr-clay", width=1.7))

    svg = wrap_svg(
        "EVS-2.2",
        "Food Web & Closed Biogeochemical Cycles",
        "One-way energy transfer across linked food webs paired with cyclic Carbon and Nitrogen loops",
        "\n  ".join(parts),
    )
    return _item(
        "evs-food-web-cycles",
        "sub-evs",
        "sub-evs-u2",
        "EVS-2.2",
        "Food Web & Biogeochemical Cycles",
        "Dual-panel diagram illustrating an interlinked terrestrial-aquatic food web alongside closed Carbon and Nitrogen biogeochemical nutrient loops.",
        ["evs", "food-web", "carbon-cycle", "nitrogen-cycle", "ecosystem"],
        svg,
    )


def _d12_evs_renewable_vs_nonrenewable() -> dict:
    parts = []
    # LEFT PANEL: RENEWABLE RESOURCES (x=32..470, y=96..364)
    parts.append(f'<rect x="32" y="96" width="438" height="270" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(_pill(92, 108, 318, 26, "RENEWABLE (INEXHAUSTIBLE / CLEAN)", PAL["moss"], PAL["moss"], "#FFFFFF", 10.8))

    ren = [
        ("Solar Energy", "Photovoltaics & thermal; abundant, zero CO2"),
        ("Wind Energy", "Kinetic turbines; coastal & plateau farms"),
        ("Hydroelectric", "Flowing rivers/dams; high output, local silt"),
        ("Geothermal", "Subsurface Earth heat; 24/7 baseload power"),
        ("Biomass / Biogas", "Crop waste & dung -> methane; rural friendly"),
    ]
    for i, (nm, desc) in enumerate(ren):
        ry = 144 + i * 42
        parts.append(f'<rect x="46" y="{ry}" width="410" height="34" rx="8" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}"/>')
        parts.append(_badge(54, ry + 6, 118, 22, nm, PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], 10.2, mono=False))
        parts.append(_txt(182, ry + 21, desc, 10.8, PAL["ink2"], "500"))

    # RIGHT PANEL: NON-RENEWABLE RESOURCES (x=490..928, y=96..364)
    parts.append(f'<rect x="490" y="96" width="438" height="270" rx="14" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')
    parts.append(_pill(550, 108, 318, 26, "NON-RENEWABLE (FINITE / FOSSIL)", PAL["clay"], PAL["clay"], "#FFFFFF", 10.8))

    nonren = [
        ("Coal", "Anthracite/Bituminous; highest CO2 & SOx", "Depletes fast"),
        ("Petroleum (Oil)", "Transport & plastics; spills & smog risk", "Geopolitical"),
        ("Natural Gas", "Methane (CNG/LNG); cleaner fossil, finite", "GHG leakage"),
        ("Nuclear (U-235)", "High energy density; radioactive waste risk", "High capex"),
    ]
    for i, (nm, desc, tag) in enumerate(nonren):
        ry = 144 + i * 52
        parts.append(f'<rect x="504" y="{ry}" width="410" height="44" rx="8" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}"/>')
        parts.append(_badge(512, ry + 11, 114, 22, nm, PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], 10.2, mono=False))
        parts.append(_txt(634, ry + 20, desc, 10.6, PAL["ink"], "600"))
        parts.append(_txt(634, ry + 36, "Risk: " + tag, 10, PAL["brick"], "700", mono=True))

    # BOTTOM STRIP: DEFORESTATION CASCADE IMPACTS (y=382..512)
    parts.append(f'<rect x="32" y="382" width="896" height="130" rx="14" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.7"/>')
    parts.append(_pill(318, 392, 324, 24, "DEFORESTATION & OVER-EXPLOITATION CASCADE", PAL["brick"], PAL["brick"], "#FFFFFF", 10.5))

    cascade = [
        ("1. Forest Clearing", "Timber, mining, dams", "& urban sprawl"),
        ("2. Soil Erosion", "Roots lost -> topsoil", "runoff & silting"),
        ("3. Hydro Disruption", "Flash floods in rain;", "droughts in summer"),
        ("4. Climate & Loss", "Higher CO2 warming", "& habitat extinction"),
    ]
    for i, (hd, s1, s2) in enumerate(cascade):
        bx = 48 + i * 222
        parts.append(f'<rect x="{bx}" y="426" width="196" height="74" rx="10" fill="{PAL["card"]}" stroke="{PAL["ochre_bd"]}" stroke-width="1.4"/>')
        parts.append(_txt(bx + 98, 446, hd, 11.8, PAL["clay"], "700", "middle"))
        parts.append(_txt(bx + 98, 467, s1, 10.8, PAL["ink2"], "500", "middle"))
        parts.append(_txt(bx + 98, 484, s2, 10.8, PAL["muted"], "400", "middle"))
        if i < 3:
            parts.append(arrow(bx + 196, 463, bx + 220, 463, color=PAL["brick"], marker="arr-clay", width=2))

    svg = wrap_svg(
        "EVS-3.1",
        "Renewable vs Non-Renewable Resources & Deforestation",
        "Comparative energy profiles paired with the four-stage ecological cascade of deforestation",
        "\n  ".join(parts),
    )
    return _item(
        "evs-renewable-vs-nonrenewable",
        "sub-evs",
        "sub-evs-u3",
        "EVS-3.1",
        "Renewable vs Non-Renewable Resources",
        "Visual contrast between clean renewable resources (Solar, Wind, Hydro, Geothermal, Biomass), finite fossil fuels, and the ecological cascade of deforestation.",
        ["evs", "renewable", "non-renewable", "deforestation", "resources"],
        svg,
    )


def _d13_evs_india_biogeo_hotspots() -> dict:
    parts = []

    # LEFT PANEL: INDIA'S 10 BIOGEOGRAPHIC ZONES (x=30..508)
    parts.append(f'<rect x="30" y="96" width="478" height="416" rx="14" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.7"/>')
    parts.append(_pill(116, 108, 306, 24, "INDIA'S 10 BIOGEOGRAPHIC ZONES (WII)", PAL["moss"], PAL["moss"], "#FFFFFF", 10.5))

    # Clean stylized India polygon centered around x=242, y=318
    india_poly = (
        "235,146 275,152 292,178 278,205 316,228 364,218 398,236 392,268 "
        "354,274 338,298 312,334 282,382 252,448 232,462 214,424 198,364 "
        "174,316 146,294 148,266 172,248 164,224 196,192 210,162"
    )
    parts.append(f'<polygon points="{india_poly}" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2" stroke-linejoin="round"/>')
    # Islands dots
    parts.append(f'<circle cx="176" cy="430" r="5" fill="{PAL["slate"]}"/>')
    parts.append(f'<circle cx="358" cy="436" r="6" fill="{PAL["slate"]}"/>')

    # Numbered markers directly inside India outline
    markers = [
        (246, 162, "1"), (272, 188, "2"), (174, 266, "3"), (206, 272, "4"),
        (212, 386, "5"), (258, 344, "6"), (286, 246, "7"), (288, 388, "8"),
        (366, 248, "9"), (358, 436, "10"),
    ]
    for mx, my, num in markers:
        parts.append(f'<circle cx="{mx}" cy="{my}" r="10" fill="{PAL["clay"] if num in ("2","5","9","10") else PAL["moss"]}" stroke="#FFFFFF" stroke-width="1.3"/>')
        parts.append(_txt(mx, my + 3.5, num, 9.5, "#FFFFFF", "700", "middle", mono=True))

    # Clean two-column legend at bottom of left panel + side labels
    z_left = [
        "1. Trans-Himalaya (Ladakh)",
        "2. Himalaya (Alpine)*",
        "3. Indian Desert (Thar)",
        "4. Semi-Arid (Gujarat/Raj.)",
        "5. Western Ghats (Endemic)*",
    ]
    z_right = [
        "6. Deccan Peninsula (42%)",
        "7. Gangetic Plain (Fertile)",
        "8. Coasts (Mangroves)",
        "9. North-East India*",
        "10. Islands (Andaman/Nic.)*",
    ]
    parts.append(f'<rect x="44" y="470" width="450" height="32" rx="8" fill="{PAL["rail"]}" stroke="{PAL["border"]}"/>')
    parts.append(_txt(269, 490, "* Red markers denote zones overlapping Global Biodiversity Hotspots", 10.5, PAL["clay"], "700", "middle"))

    # Compact zone directory boxes on left & right margins inside panel 1
    for i, txt in enumerate(z_left):
        parts.append(_txt(42, 162 + i * 19, txt, 9.8, PAL["ink"], "600"))
    for i, txt in enumerate(z_right):
        parts.append(_txt(332, 316 + i * 19, txt, 9.8, PAL["ink"], "600"))

    # Wait: let's double check if z_left (x=42..180, y=162..238) overlaps India polygon (x=146..235 at y=224..294)!
    # Let's make it 100% collision-free: shift India polygon to x-center ~268, y=144..346 (scaled slightly smaller) and put a crisp 2-column 10-zone table cleanly BELOW it at y=362..498!
    parts = []
    parts.append(f'<rect x="30" y="96" width="478" height="416" rx="14" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.7"/>')
    parts.append(_pill(116, 108, 306, 24, "INDIA'S 10 BIOGEOGRAPHIC ZONES (WII)", PAL["moss"], PAL["moss"], "#FFFFFF", 10.5))

    # Scaled, crisp India schematic centered at x=268, y=144..344
    india_sm = (
        "256,144 282,148 294,164 286,182 312,196 344,190 366,204 362,224 "
        "336,228 324,246 306,268 286,298 268,340 254,346 242,322 232,286 "
        "214,254 194,240 196,222 212,210 208,194 230,174 240,154"
    )
    parts.append(f'<polygon points="{india_sm}" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="2" stroke-linejoin="round"/>')
    # Markers cleanly placed
    m_sm = [
        (264, 156, "1", False), (282, 174, "2", True), (212, 224, "3", False), (236, 228, "4", False),
        (240, 298, "5", True), (272, 272, "6", False), (294, 208, "7", False), (292, 304, "8", False),
        (344, 212, "9", True), (344, 326, "10", True),
    ]
    for mx, my, num, is_hot in m_sm:
        col = PAL["clay"] if is_hot else PAL["moss"]
        parts.append(f'<circle cx="{mx}" cy="{my}" r="9.5" fill="{col}" stroke="#FFFFFF" stroke-width="1.3"/>')
        parts.append(_txt(mx, my + 3.5, num, 9, "#FFFFFF", "700", "middle", mono=True))

    # Side badges flanking the map (plenty of empty whitespace left & right of India)
    parts.append(_badge(46, 178, 128, 36, "2.4% World Land", PAL["rail"], PAL["border_strong"], PAL["ink"], 10.5))
    parts.append(_badge(46, 224, 128, 36, "~8% Global Species", PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], 10.5))
    parts.append(_badge(46, 270, 128, 36, "Megadiverse Nation", PAL["ochre_bg"], PAL["ochre_bd"], PAL["ochre"], 10.2))
    parts.append(_badge(386, 260, 108, 28, "Red = Hotspot", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], 9.8))

    # Crisp 2-column 10-zone directory at y=358..500 (zero overlap with map!)
    parts.append(f'<rect x="44" y="358" width="450" height="142" rx="10" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}"/>')
    for i, txt in enumerate(z_left):
        parts.append(_txt(56, 380 + i * 25, txt, 10.8, PAL["clay"] if "*" in txt else PAL["ink"], "700" if "*" in txt else "500"))
    for i, txt in enumerate(z_right):
        parts.append(_txt(278, 380 + i * 25, txt, 10.8, PAL["clay"] if "*" in txt else PAL["ink"], "700" if "*" in txt else "500"))

    # RIGHT PANEL: 4 GLOBAL BIODIVERSITY HOTSPOTS (x=524..930)
    parts.append(f'<rect x="524" y="96" width="406" height="416" rx="14" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="1.7"/>')
    parts.append(_pill(582, 108, 290, 24, "INDIA'S 4 BIODIVERSITY HOTSPOTS", PAL["clay"], PAL["clay"], "#FFFFFF", 10.5))

    hotspots = [
        ("1. The Himalaya", "Entire Indian Himalayan arc", "Endemics: Snow Leopard, Red Panda, Musk Deer"),
        ("2. Western Ghats & Sri Lanka", "1,600 km Sahyadri range (Maharashtra -> Kerala)", "Endemics: Lion-tailed Macaque, Nilgiri Tahr"),
        ("3. Indo-Burma Region", "North-East India (south of Brahmaputra)", "Endemics: Sangai Deer, Hollock Gibbon, Orchids"),
        ("4. Sundaland (Nicobar)", "Nicobar Island group & marine coral reefs", "Endemics: Nicobar Megapode, Dugong, Reefs"),
    ]
    for i, (nm, loc, sp) in enumerate(hotspots):
        hy = 144 + i * 74
        parts.append(f'<rect x="538" y="{hy}" width="378" height="64" rx="10" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.4"/>')
        parts.append(_txt(552, hy + 20, nm, 12.2, PAL["clay"], "700"))
        parts.append(_txt(552, hy + 38, loc, 10.5, PAL["muted"], "600"))
        parts.append(_txt(552, hy + 55, sp, 10.5, PAL["ink"], "500"))

    # Norman Myers Criteria box
    parts.append(f'<rect x="538" y="442" width="378" height="58" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.4"/>')
    parts.append(_txt(727, 463, "Norman Myers Hotspot Criteria (2 Must-Meet Rules)", 11, PAL["ochre"], "700", "middle"))
    parts.append(_txt(727, 484, "1) >= 1,500 endemic plants   &   2) >= 70% habitat lost", 10.2, PAL["ink"], "600", "middle"))

    svg = wrap_svg(
        "EVS-4.1",
        "India's 10 Biogeographic Zones & 4 Hotspots",
        "Schematic biodiversity atlas highlighting Wildlife Institute of India zones and global hotspots",
        "\n  ".join(parts),
    )
    return _item(
        "evs-india-biogeo-hotspots",
        "sub-evs",
        "sub-evs-u4",
        "EVS-4.1",
        "India's Biogeographic Zones & Hotspots",
        "Schematic diagram of India's 10 biogeographic zones paired with the 4 global biodiversity hotspots (Himalaya, Western Ghats, Indo-Burma, Sundaland).",
        ["evs", "biodiversity", "hotspots", "biogeographic-zones", "india"],
        svg,
    )


def _d14_evs_conservation_values() -> dict:
    parts = []

    # LEFT HALF: IN-SITU vs EX-SITU CONSERVATION (x=30..476)
    parts.append(f'<rect x="30" y="96" width="446" height="416" rx="14" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    parts.append(_pill(118, 108, 270, 24, "BIODIVERSITY CONSERVATION", PAL["ink"], PAL["ink"], "#FFFFFF", 10.5))

    # IN-SITU CARD
    parts.append(f'<rect x="44" y="144" width="418" height="174" rx="12" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.7"/>')
    parts.append(_txt(60, 168, "IN-SITU (On-Site • Inside Natural Habitat)", 13, PAL["moss"], "700"))
    parts.append(_txt(60, 187, "Protects entire ecosystem + natural evolutionary processes", 10.8, PAL["ink2"], "500"))
    insitu = [
        ("National Parks", "Strict protection; no grazing (Jim Corbett, Kaziranga)"),
        ("Wildlife Sanctuaries", "Species-focused; limited rights (Bharatpur, Periyar)"),
        ("Biosphere Reserves", "Core + Buffer + Transition zones (Nilgiri, Sundarbans)"),
        ("Sacred Groves", "Community-protected forest patches (Deorai, Khasi)"),
    ]
    for i, (k, v) in enumerate(insitu):
        iy = 200 + i * 28
        parts.append(_badge(58, iy, 128, 22, k, PAL["card"], PAL["moss_bd"], PAL["moss"], 10, mono=False))
        parts.append(_txt(194, iy + 15, v, 10.3, PAL["ink"], "500"))

    # EX-SITU CARD
    parts.append(f'<rect x="44" y="330" width="418" height="168" rx="12" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.7"/>')
    parts.append(_txt(60, 354, "EX-SITU (Off-Site • Controlled Facilities)", 13, PAL["slate"], "700"))
    parts.append(_txt(60, 373, "Emergency rescue & genetic backup for endangered species", 10.8, PAL["ink2"], "500"))
    exsitu = [
        ("Seed & Gene Banks", "NBPGR, Svalbard Vault; crop germplasms"),
        ("Cryopreservation", "Gametes/embryos stored in Liquid N2 (-196 C)"),
        ("Zoological Parks", "Captive breeding & public education"),
        ("Botanical Gardens", "Rare flora cultivation (Howrah, Ooty)"),
    ]
    for i, (k, v) in enumerate(exsitu):
        ey = 386 + i * 26
        parts.append(_badge(58, ey, 128, 21, k, PAL["card"], PAL["slate_bd"], PAL["slate"], 10, mono=False))
        parts.append(_txt(194, ey + 14.5, v, 10.3, PAL["ink"], "500"))

    # RIGHT HALF: 6 BIODIVERSITY VALUES WHEEL (x=492..930)
    parts.append(f'<rect x="492" y="96" width="438" height="416" rx="14" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.6"/>')
    parts.append(_pill(586, 108, 250, 24, "6 VALUES OF BIODIVERSITY", PAL["ochre"], PAL["ochre"], "#FFFFFF", 10.5))

    wcx, wcy = 711, 316
    vals = [
        ("Consumptive Use", "Food, fuelwood, drugs", "directly harvested", 627, 144, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
        ("Productive Use", "Timber, silk, ivory,", "market commodities", 748, 224, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
        ("Social Value", "Tulsi, Peepal, tribal", "cultural heritage", 748, 350, PAL["ochre"], PAL["card"], PAL["ochre_bd"]),
        ("Ethical Value", "'All life has right", "to exist' (Intrinsic)", 627, 434, PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]),
        ("Aesthetic Value", "Eco-tourism, nature", "beauty & peace", 506, 350, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
        ("Option Value", "Future undiscovered", "cures (cancer drugs)", 506, 224, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
    ]

    # Spokes first
    for _, _, _, vx, vy, col, _, _ in vals:
        parts.append(f'<line x1="{wcx}" y1="{wcy}" x2="{vx+84}" y2="{vy+32}" stroke="{col}" stroke-width="2" opacity="0.75"/>')

    # Center hub
    parts.append(f'<circle cx="{wcx}" cy="{wcy}" r="50" fill="{PAL["card"]}" stroke="{PAL["ochre"]}" stroke-width="2.4"/>')
    parts.append(_txt(wcx, wcy - 6, "WHY", 12, PAL["ochre"], "700", "middle", mono=True))
    parts.append(_txt(wcx, wcy + 11, "PROTECT", 12.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(wcx, wcy + 27, "NATURE?", 11, PAL["muted"], "700", "middle", mono=True))

    # 6 Value Cards (168x64 each)
    for title, l1, l2, vx, vy, col, bg, bd in vals:
        parts.append(f'<rect x="{vx}" y="{vy}" width="168" height="64" rx="10" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.6"/>')
        parts.append(f'<rect x="{vx}" y="{vy}" width="168" height="20" rx="9" fill="{bg}"/>')
        parts.append(_txt(vx + 84, vy + 14, title, 10.8, col, "700", "middle"))
        parts.append(_txt(vx + 84, vy + 36, l1, 10.2, PAL["ink2"], "500", "middle"))
        parts.append(_txt(vx + 84, vy + 52, l2, 10.2, PAL["muted"], "400", "middle"))

    svg = wrap_svg(
        "EVS-4.5",
        "Conservation Strategies & 6 Biodiversity Values",
        "In-Situ (on-site) vs Ex-Situ (off-site) conservation paired with the 6-value biodiversity wheel",
        "\n  ".join(parts),
    )
    return _item(
        "evs-conservation-values",
        "sub-evs",
        "sub-evs-u4",
        "EVS-4.5",
        "In-Situ vs Ex-Situ Conservation & Values",
        "Comparative layout contrasting In-Situ and Ex-Situ conservation methods alongside the 6-value radial biodiversity wheel.",
        ["evs", "conservation", "in-situ", "ex-situ", "biodiversity-values"],
        svg,
    )


# =============================================================================
# INDIAN KNOWLEDGE SYSTEM (sub-iks, 6 diagrams)
# =============================================================================

def _d15_iks_chaturdasha_vidyasthana() -> dict:
    parts = []
    cx, cy = 480, 306

    # Subtle radial ring
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="270" ry="152" fill="none" stroke="{PAL["border"]}" stroke-width="1.4" stroke-dasharray="6,5"/>')

    # TOP ARC: 4 VEDAS (Moss)
    vedas = [
        ("1. Rigveda", "Hymns & cosmology"),
        ("2. Yajurveda", "Ritual prose & yajna"),
        ("3. Samaveda", "Melodies & music"),
        ("4. Atharvaveda", "Medicine & daily life"),
    ]
    for i, (t, s) in enumerate(vedas):
        vx = 112 + i * 188
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{vx+86}" y2="152" stroke="{PAL["moss_bd"]}" stroke-width="1.8"/>')
        parts.append(rect_box(vx, 100, 172, 54, t, s, fill=PAL["moss_bg"], stroke=PAL["moss"], title_color=PAL["moss"], title_size=12.5))

    # BOTTOM ARC: 4 UPANGAS (Ochre/Clay)
    upangas = [
        ("11. Purana", "History & cosmology"),
        ("12. Nyaya", "Logic & epistemology"),
        ("13. Mimamsa", "Hermeneutics & ritual"),
        ("14. Dharmashastra", "Law, ethics & polity"),
    ]
    for i, (t, s) in enumerate(upangas):
        ux = 112 + i * 188
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{ux+86}" y2="458" stroke="{PAL["ochre_bd"]}" stroke-width="1.8"/>')
        parts.append(rect_box(ux, 456, 172, 54, t, s, fill=PAL["ochre_bg"], stroke=PAL["ochre"], title_color=PAL["ochre"], title_size=12.2))

    # LEFT FLANK: 3 VEDANGAS (Slate)
    v_left = [
        ("5. Shiksha", "Phonetics & pronunciation"),
        ("6. Chandas", "Prosody & poetic meters"),
        ("7. Vyakarana", "Grammar (Panini's system)"),
    ]
    for i, (t, s) in enumerate(v_left):
        ly = 186 + i * 86
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="254" y2="{ly+32}" stroke="{PAL["slate_bd"]}" stroke-width="1.8"/>')
        parts.append(rect_box(34, ly, 220, 64, t, s, fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=12.5))

    # RIGHT FLANK: 3 VEDANGAS (Slate)
    v_right = [
        ("8. Nirukta", "Etymology & word roots"),
        ("9. Jyotisha", "Astronomy & calendars"),
        ("10. Kalpa", "Ritual & Sulba geometry"),
    ]
    for i, (t, s) in enumerate(v_right):
        ry = 186 + i * 86
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="706" y2="{ry+32}" stroke="{PAL["slate_bd"]}" stroke-width="1.8"/>')
        parts.append(rect_box(706, ry, 220, 64, t, s, fill=PAL["slate_bg"], stroke=PAL["slate"], title_color=PAL["slate"], title_size=12.5))

    # Group pill tags cleanly placed between hub and arcs
    parts.append(_pill(402, 174, 156, 22, "4 VEDAS (SHRUTI)", PAL["moss"], PAL["moss"], "#FFFFFF", 10))
    parts.append(_pill(394, 414, 172, 22, "4 UPANGAS (PILLARS)", PAL["ochre"], PAL["ochre"], "#FFFFFF", 10))
    parts.append(_pill(270, 294, 108, 24, "3 VEDANGAS", PAL["slate"], PAL["slate"], "#FFFFFF", 9.8))
    parts.append(_pill(582, 294, 108, 24, "3 VEDANGAS", PAL["slate"], PAL["slate"], "#FFFFFF", 9.8))

    # Central Hub
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="82" fill="{PAL["card"]}" stroke="{PAL["clay"]}" stroke-width="2.6"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="73" fill="{PAL["clay_bg"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.2"/>')
    parts.append(_txt(cx, cy - 22, "CHATURDASHA", 11, PAL["clay"], "700", "middle", mono=True))
    parts.append(_txt(cx, cy - 2, "VIDYASTHANA", 13.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(cx, cy + 19, "14 Abodes of", 11.5, PAL["ink2"], "600", "middle"))
    parts.append(_txt(cx, cy + 35, "Knowledge", 11.5, PAL["ink2"], "600", "middle"))
    parts.append(_txt(cx, cy + 53, "4 + 6 + 4 = 14", 10.5, PAL["clay"], "700", "middle", mono=True))

    svg = wrap_svg(
        "IKS-1.1",
        "Chaturdasha Vidyasthana — 14 Abodes of Knowledge",
        "Classical IKS radial taxonomy integrating 4 Vedas, 6 Vedangas (Auxiliary Limbs), and 4 Upangas",
        "\n  ".join(parts),
    )
    return _item(
        "iks-chaturdasha-vidyasthana",
        "sub-iks",
        "sub-iks-u1",
        "IKS-1.1",
        "Chaturdasha Vidyasthana (14 Abodes)",
        "Radial knowledge wheel presenting the 14 classical Indian disciplines: 4 Vedas, 6 Vedangas, and 4 Upangas.",
        ["iks", "chaturdasha-vidyasthana", "vedas", "vedangas", "upangas"],
        svg,
    )


def _d16_iks_vedic_four_layers() -> dict:
    parts = []

    # LEFT ARCHITECTURE: 4-LAYER VEDIC CORPUS (x=34..616)
    parts.append(_pill(160, 98, 326, 24, "FOUR INTERNAL LAYERS OF EVERY VEDA", PAL["ink"], PAL["ink"], "#FFFFFF", 10.5))

    # Upward vertical progression arrow on far left
    parts.append(f'<line x1="60" y1="496" x2="60" y2="146" stroke="{PAL["ochre"]}" stroke-width="2.5" marker-end="url(#arr)"/>')
    parts.append(f'<text x="48" y="322" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{PAL["ochre"]}" transform="rotate(-90 48 322)">RITUAL (KARMA)  --->  WISDOM (JNANA)</text>')

    layers = [
        (
            "LAYER 4 • CROWN", "Upanishads (Vedanta)", "JNANA KANDA",
            "Philosophical dialogues on Brahman (Ultimate Reality), Atman (Self) & Moksha.",
            "Examples: Isha, Katha, Mundaka, Brihadaranyaka",
            136, 476, PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
        (
            "LAYER 3 • BRIDGE", "Aranyakas (Forest Treatises)", "UPASANA KANDA",
            "Contemplative & symbolic meaning of rituals studied in quiet forest retreats.",
            "Bridge from external ceremony to internal meditation",
            232, 496, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            "LAYER 2 • MANUAL", "Brahmanas (Prose Expositions)", "KARMA KANDA",
            "Detailed prose instructions for performing yajnas, sacrifices & liturgy.",
            "Examples: Shatapatha Brahmana, Aitareya Brahmana",
            328, 516, PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
        (
            "LAYER 1 • BASE", "Samhitas (Core Mantra Hymns)", "MANTRA BASE",
            "Foundational metrical verses, chants & invocations of each of the 4 Vedas.",
            "Rig, Yajur, Sama & Atharva Samhitas",
            424, 536, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
    ]

    for tag, title, kanda, d1, d2, y, w, col, bg, bd in layers:
        x = 80
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="82" rx="12" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="10" fill="{bg}"/>')
        parts.append(_txt(x + 14, y + 16, tag, 10, col, "700", mono=True))
        parts.append(_txt(x + w - 14, y + 16, kanda, 10, col, "700", "end", mono=True))
        parts.append(_txt(x + 14, y + 45, title, 14, PAL["ink"], "700"))
        parts.append(_txt(x + 14, y + 63, d1, 10.6, PAL["ink2"], "500"))
        parts.append(_txt(x + 14, y + 76, d2, 9.8, PAL["muted"], "400"))

    # RIGHT PANEL: PARA vs APARA VIDYA (Mundaka Upanishad) (x=638..928)
    parts.append(f'<rect x="638" y="98" width="290" height="408" rx="14" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    parts.append(_pill(670, 112, 226, 24, "MUNDAKA UPANISHAD DUALITY", PAL["moss"], PAL["moss"], "#FFFFFF", 10.2))

    # Para Vidya Card
    parts.append(f'<rect x="652" y="152" width="262" height="162" rx="12" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.8"/>')
    parts.append(_txt(783, 176, "PARA VIDYA", 14.5, PAL["ochre"], "700", "middle"))
    parts.append(_txt(783, 194, "(Higher / Transcendental Knowledge)", 10.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(666, 218, "• Realization of Akshara (Imperishable)", 10.8, PAL["ink2"], "500"))
    parts.append(_txt(666, 238, "• Self-knowledge (Atman = Brahman)", 10.8, PAL["ink2"], "500"))
    parts.append(_txt(666, 258, "• Leads to inner freedom (Moksha)", 10.8, PAL["ink2"], "500"))
    parts.append(_txt(666, 278, "• Experiential wisdom beyond books", 10.8, PAL["ink2"], "500"))
    parts.append(_badge(682, 288, 202, 18, "Aligned with Upanishads", PAL["card"], PAL["ochre_bd"], PAL["ochre"], 9.5))

    # Apara Vidya Card
    parts.append(f'<rect x="652" y="328" width="262" height="164" rx="12" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.8"/>')
    parts.append(_txt(783, 352, "APARA VIDYA", 14.5, PAL["slate"], "700", "middle"))
    parts.append(_txt(783, 370, "(Lower / Empirical & Textual Knowledge)", 10.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(666, 394, "• 4 Vedas & 6 Vedangas (texts)", 10.8, PAL["ink2"], "500"))
    parts.append(_txt(666, 414, "• Sciences, Math, Ayurveda, Arts", 10.8, PAL["ink2"], "500"))
    parts.append(_txt(666, 434, "• Material prosperity & civic skill", 10.8, PAL["ink2"], "500"))
    parts.append(_txt(666, 454, "• Foundation for society & ethics", 10.8, PAL["ink2"], "500"))
    parts.append(_badge(682, 464, 202, 18, "Complements Para Vidya", PAL["card"], PAL["slate_bd"], PAL["slate"], 9.5))

    svg = wrap_svg(
        "IKS-1.2",
        "Four Architectural Layers of the Vedas & Vidya Duality",
        "Structural progression from Samhita mantras to Upanishadic wisdom alongside Para vs Apara Vidya",
        "\n  ".join(parts),
    )
    return _item(
        "iks-vedic-four-layers",
        "sub-iks",
        "sub-iks-u1",
        "IKS-1.2",
        "Vedic Four Layers & Para/Apara Vidya",
        "Architectural 4-tier breakdown of Samhita, Brahmana, Aranyaka, and Upanishad inside every Veda paired with the Mundaka Upanishad Para vs Apara Vidya framework.",
        ["iks", "vedas", "samhita", "upanishad", "para-vidya"],
        svg,
    )


def _d17_iks_darshanas_map() -> dict:
    parts = []
    # Root box
    parts.append(rect_box(322, 94, 316, 40, "BHARATIYA DARSHANA (9 Classical Schools)", "", fill=PAL["rail"], stroke=PAL["ink"], title_color=PAL["ink"], title_size=13))
    parts.append(f'<line x1="480" y1="134" x2="480" y2="152" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(f'<line x1="304" y1="152" x2="762" y2="152" stroke="{PAL["ink2"]}" stroke-width="2"/>')
    parts.append(arrow(304, 152, 304, 170, color=PAL["moss"], marker="arr-moss"))
    parts.append(arrow(762, 152, 762, 170, color=PAL["clay"], marker="arr-clay"))

    # LEFT GROUP: 6 ORTHODOX (ASTIKA / SHAD-DARSHANA) (x=30..578)
    parts.append(f'<rect x="30" y="172" width="548" height="338" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.8"/>')
    parts.append(_txt(304, 196, "ASTIKA / ORTHODOX  (Shad-Darshana — 6 Schools)", 13, PAL["moss"], "700", "middle"))
    parts.append(_txt(304, 213, "Accepts the epistemic authority of the Vedas  •  Traditionally grouped in 3 allied pairs", 10.5, PAL["ink2"], "500", "middle"))

    pairs = [
        (
            ("1. Nyaya", "Sage Gautama", "Logic, 4 Pramanas &", "debate methodology"),
            ("2. Vaisheshika", "Sage Kanada", "Atomic theory (Anu) &", "7 Padarthas (categories)"),
            226
        ),
        (
            ("3. Sankhya", "Sage Kapila", "Dualism: Purusha (Spirit)", "& Prakriti (Nature)"),
            ("4. Yoga", "Sage Patanjali", "8-Limb Ashtanga Yoga", "for mind mastery"),
            320
        ),
        (
            ("5. Purva Mimamsa", "Sage Jaimini", "Dharma, Vedic rituals", "& textual analysis"),
            ("6. Vedanta", "Badarayana (Uttara)", "Brahman, Advaita,", "Vishishtadvaita, Dvaita"),
            414
        ),
    ]
    for left_s, right_s, py in pairs:
        # Left card
        parts.append(f'<rect x="44" y="{py}" width="246" height="82" rx="10" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}" stroke-width="1.4"/>')
        parts.append(_txt(56, py + 21, left_s[0], 12.2, PAL["moss"], "700"))
        parts.append(_badge(176, py + 7, 106, 19, left_s[1], PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], 9.2, mono=False))
        parts.append(_txt(56, py + 44, left_s[2], 10.8, PAL["ink"], "500"))
        parts.append(_txt(56, py + 62, left_s[3], 10.8, PAL["muted"], "400"))

        # Pair connector
        parts.append(f'<line x1="290" y1="{py+41}" x2="318" y2="{py+41}" stroke="{PAL["moss"]}" stroke-width="2" stroke-dasharray="3,2"/>')

        # Right card
        parts.append(f'<rect x="318" y="{py}" width="246" height="82" rx="10" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}" stroke-width="1.4"/>')
        parts.append(_txt(330, py + 21, right_s[0], 12.2, PAL["moss"], "700"))
        parts.append(_badge(446, py + 7, 110, 19, right_s[1], PAL["moss_bg"], PAL["moss_bd"], PAL["moss"], 9.0, mono=False))
        parts.append(_txt(330, py + 44, right_s[2], 10.8, PAL["ink"], "500"))
        parts.append(_txt(330, py + 62, right_s[3], 10.8, PAL["muted"], "400"))

    # RIGHT GROUP: 3 HETERODOX (NASTIKA) (x=594..930)
    parts.append(f'<rect x="594" y="172" width="336" height="338" rx="14" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')
    parts.append(_txt(762, 196, "NASTIKA / HETERODOX  (3 Schools)", 13, PAL["clay"], "700", "middle"))
    parts.append(_txt(762, 213, "Independent of Vedic textual authority", 10.5, PAL["ink2"], "500", "middle"))

    het = [
        ("7. Charvaka (Lokayata)", "Brihaspati", "Materialism; direct perception (Pratyaksha)", "is the only valid source of knowledge."),
        ("8. Buddhism", "Gautama Buddha", "Four Noble Truths, Eightfold Path,", "Anatta (non-self), Middle Way & Nirvana."),
        ("9. Jainism", "Tirthankara Mahavira", "Anekantavada (many-sided truth),", "Ahimsa (non-violence) & Karma liberation."),
    ]
    for i, (nm, fnd, d1, d2) in enumerate(het):
        hy = 226 + i * 94
        parts.append(f'<rect x="608" y="{hy}" width="308" height="82" rx="10" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.5"/>')
        parts.append(_txt(620, hy + 21, nm, 12.2, PAL["clay"], "700"))
        parts.append(_badge(784, hy + 7, 124, 19, fnd, PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], 9.2, mono=False))
        parts.append(_txt(620, hy + 45, d1, 10.8, PAL["ink"], "500"))
        parts.append(_txt(620, hy + 64, d2, 10.8, PAL["muted"], "400"))

    svg = wrap_svg(
        "IKS-2.1",
        "Indian Philosophy — Complete Darshanas Taxonomy",
        "6 Orthodox (Shad-Darshana) schools in allied pairs contrasted with 3 Heterodox (Nastika) traditions",
        "\n  ".join(parts),
    )
    return _item(
        "iks-darshanas-map",
        "sub-iks",
        "sub-iks-u2",
        "IKS-2.1",
        "Indian Philosophy (Darshanas) Map",
        "Complete taxonomy separating the 6 Orthodox Shad-Darshana schools (Nyaya, Vaisheshika, Sankhya, Yoga, Mimamsa, Vedanta) from the 3 Heterodox Nastika traditions (Charvaka, Buddhism, Jainism).",
        ["iks", "darshanas", "philosophy", "astika", "nastika"],
        svg,
    )


def _d18_iks_bhakti_sufi_synthesis() -> dict:
    parts = []

    # 3 Columns above a unifying Cultural Synthesis bridge
    # COL 1: NIRGUNA BHAKTI
    parts.append(f'<rect x="32" y="98" width="286" height="316" rx="14" fill="{PAL["slate_bg"]}" stroke="{PAL["slate"]}" stroke-width="1.7"/>')
    parts.append(_pill(72, 110, 206, 24, "NIRGUNA BHAKTI (FORMLESS)", PAL["slate"], PAL["slate"], "#FFFFFF", 10.2))
    parts.append(_txt(175, 152, "God without form, attributes or idols", 10.8, PAL["ink2"], "600", "middle"))

    nirg = [
        ("Sant Kabir (Varanasi)", "Bijak & Dohas; bridged Hindu-Muslim", "unity; rejected empty ritual & caste"),
        ("Guru Nanak Dev (Punjab)", "Founder of Sikhism; Ek Onkar,", "Langar equality & Naam Japna"),
        ("Sant Ravidas & Dadu", "Universal brotherhood & dignity", "of honest labor (Begumpura vision)"),
    ]
    for i, (nm, d1, d2) in enumerate(nirg):
        ny = 166 + i * 78
        parts.append(f'<rect x="46" y="{ny}" width="258" height="68" rx="10" fill="{PAL["card"]}" stroke="{PAL["slate_bd"]}"/>')
        parts.append(_txt(58, ny + 20, nm, 11.8, PAL["slate"], "700"))
        parts.append(_txt(58, ny + 39, d1, 10.4, PAL["ink"], "500"))
        parts.append(_txt(58, ny + 56, d2, 10.4, PAL["muted"], "400"))

    # COL 2: SAGUNA BHAKTI
    parts.append(f'<rect x="336" y="98" width="288" height="316" rx="14" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="1.7"/>')
    parts.append(_pill(378, 110, 204, 24, "SAGUNA BHAKTI (WITH FORM)", PAL["ochre"], PAL["ochre"], "#FFFFFF", 10.2))
    parts.append(_txt(480, 152, "Personal devotion to Vishnu, Shiva, Devi", 10.8, PAL["ink2"], "600", "middle"))

    sag = [
        ("South: Alvars & Nayanars", "Tamil hymns (7th-9th CE); Ramanuja", "& Basavanna's Virashaiva reform"),
        ("Maharashtra: Warkari Saints", "Jnaneshwar, Namdev, Eknath,", "Tukaram (Abhangs to Vitthala)"),
        ("North & East Devotion", "Mirabai, Tulsidas (Ramcharitmanas),", "Surdas & Chaitanya Mahaprabhu"),
    ]
    for i, (nm, d1, d2) in enumerate(sag):
        sy = 166 + i * 78
        parts.append(f'<rect x="350" y="{sy}" width="260" height="68" rx="10" fill="{PAL["card"]}" stroke="{PAL["ochre_bd"]}"/>')
        parts.append(_txt(362, sy + 20, nm, 11.8, PAL["ochre"], "700"))
        parts.append(_txt(362, sy + 39, d1, 10.4, PAL["ink"], "500"))
        parts.append(_txt(362, sy + 56, d2, 10.4, PAL["muted"], "400"))

    # COL 3: SUFI TRADITIONS
    parts.append(f'<rect x="642" y="98" width="286" height="316" rx="14" fill="{PAL["moss_bg"]}" stroke="{PAL["moss"]}" stroke-width="1.7"/>')
    parts.append(_pill(684, 110, 202, 24, "SUFI SILSILAS (MYSTICISM)", PAL["moss"], PAL["moss"], "#FFFFFF", 10.2))
    parts.append(_txt(785, 152, "Direct love of God (Ishq) & service", 10.8, PAL["ink2"], "600", "middle"))

    sufi = [
        ("Chishti Order (Most Popular)", "Khwaja Moinuddin (Ajmer),", "Nizamuddin Auliya, Baba Farid"),
        ("Suhrawardi Order (Sindh)", "Bahauddin Zakariya (Multan);", "engaged with state & scholarship"),
        ("Practices & Cultural Bridges", "Khanqah hospices, Sama (Qawwali),", "Amir Khusrau's Hindavi poetry"),
    ]
    for i, (nm, d1, d2) in enumerate(sufi):
        uy = 166 + i * 78
        parts.append(f'<rect x="656" y="{uy}" width="258" height="68" rx="10" fill="{PAL["card"]}" stroke="{PAL["moss_bd"]}"/>')
        parts.append(_txt(668, uy + 20, nm, 11.8, PAL["moss"], "700"))
        parts.append(_txt(668, uy + 39, d1, 10.4, PAL["ink"], "500"))
        parts.append(_txt(668, uy + 56, d2, 10.4, PAL["muted"], "400"))

    # Converging arrows to Bottom Synthesis Banner
    parts.append(arrow(175, 414, 175, 438, color=PAL["slate"], marker="arr-slate", width=2))
    parts.append(arrow(480, 414, 480, 438, color=PAL["ochre"], marker="arr", width=2))
    parts.append(arrow(785, 414, 785, 438, color=PAL["moss"], marker="arr-moss", width=2))

    parts.append(f'<rect x="32" y="440" width="896" height="72" rx="14" fill="{PAL["clay_bg"]}" stroke="{PAL["clay"]}" stroke-width="1.8"/>')
    parts.append(_txt(480, 463, "SYNCRETIC INDIAN RENAISSANCE (GANGA-JAMUNI TEHZEEB)", 13, PAL["clay"], "700", "middle"))
    parts.append(_txt(480, 484, "Shared Pillars:  Vernacular Languages (Marathi, Hindi, Punjabi, Tamil)  •  Devotional Music (Bhajan, Kirtan, Qawwali)", 11.2, PAL["ink"], "600", "middle"))
    parts.append(_txt(480, 502, "Social Reform:  Rejection of Rigid Caste Hierarchy  •  Compassion, Equality & Universal Brotherhood", 11, PAL["ink2"], "400", "middle"))

    svg = wrap_svg(
        "IKS-2.2",
        "Bhakti–Sufi Devotional Traditions & Cultural Synthesis",
        "Regional mapping of Nirguna Bhakti, Saguna Bhakti, and Chishti/Suhrawardi Sufi movements",
        "\n  ".join(parts),
    )
    return _item(
        "iks-bhakti-sufi-synthesis",
        "sub-iks",
        "sub-iks-u2",
        "IKS-2.2",
        "Bhakti–Sufi Devotional Synthesis",
        "Visual chart comparing Nirguna Bhakti saints, Saguna regional traditions, and Chishti/Suhrawardi Sufi orders converging into India's syncretic cultural heritage.",
        ["iks", "bhakti", "sufi", "nirguna", "saguna", "synthesis"],
        svg,
    )


def _d19_iks_math_astronomy_timeline() -> dict:
    parts = []
    # Central horizontal timeline spine at y=306
    parts.append(f'<line x1="46" y1="306" x2="914" y2="306" stroke="{PAL["ink"]}" stroke-width="3.2" marker-end="url(#arr)"/>')

    # 6 alternating milestones (3 above spine, 3 below spine) — generous spacing, zero overlap!
    milestones = [
        (
            116, True, "~800 BCE", "Sulba Sutras", "Baudhayana & Apastamba",
            "Pythagorean theorem for", "altars; sqrt(2) = 1.414215",
            PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
        (
            262, False, "300 BCE–400 CE", "Zero & Decimal", "Pingala & Bakhshali",
            "Place-value base-10,", "Shunya (0) & binary meters",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            408, True, "499 CE", "Aryabhata", "Aryabhatiya (Kusumapura)",
            "pi = 3.1416; sine tables;", "Earth rotates on its axis",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
        (
            554, False, "628 CE", "Brahmagupta", "Brahmasphutasiddhanta",
            "Rules for zero & negative", "numbers; cyclic quads",
            PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
        (
            700, True, "1150 CE", "Bhaskara II", "Lilavati & Bijaganita",
            "Chakravala Pell solver;", "instantaneous motion (calc.)",
            PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            842, False, "~1400 CE", "Madhava (Kerala)", "Kerala School of Math",
            "Infinite series for pi,", "sin(x), cos(x) & arctan(x)",
            PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]
        ),
    ]

    for cx, is_top, era, title, sub, l1, l2, col, bg, bd in milestones:
        # Era dot on spine
        parts.append(f'<circle cx="{cx}" cy="306" r="9" fill="{col}" stroke="#FFFFFF" stroke-width="2.2"/>')
        cw, ch = 224, 146
        bx = max(32, min(928 - cw, cx - cw / 2))

        if is_top:
            by = 104
            # Stem from card bottom to spine
            parts.append(f'<line x1="{cx}" y1="{by+ch}" x2="{cx}" y2="296" stroke="{col}" stroke-width="2" stroke-dasharray="4,3"/>')
            # Era pill right below spine
            parts.append(_pill(cx - 56, 322, 112, 22, era, bg, bd, col, 9.8))
        else:
            by = 362
            # Stem from spine to card top
            parts.append(f'<line x1="{cx}" y1="316" x2="{cx}" y2="{by}" stroke="{col}" stroke-width="2" stroke-dasharray="4,3"/>')
            # Era pill right above spine
            parts.append(_pill(cx - 58, 268, 116, 22, era, bg, bd, col, 9.6))

        # Card
        parts.append(f'<rect x="{bx}" y="{by}" width="{cw}" height="{ch}" rx="12" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.7"/>')
        parts.append(f'<rect x="{bx}" y="{by}" width="{cw}" height="26" rx="10" fill="{bg}"/>')
        parts.append(_txt(bx + cw / 2, by + 18, title, 12.5, col, "700", "middle"))
        parts.append(_txt(bx + cw / 2, by + 46, sub, 10.5, PAL["muted"], "700", "middle"))
        parts.append(f'<line x1="{bx+14}" y1="{by+58}" x2="{bx+cw-14}" y2="{by+58}" stroke="{PAL["border"]}" stroke-width="1"/>')
        parts.append(_txt(bx + cw / 2, by + 84, l1, 11.2, PAL["ink"], "600", "middle"))
        parts.append(_txt(bx + cw / 2, by + 106, l2, 11.2, PAL["ink2"], "500", "middle"))
        parts.append(_badge(bx + 24, by + 118, cw - 48, 19, era, PAL["rail"], PAL["border"], PAL["ink2"], 9.5))

    svg = wrap_svg(
        "IKS-3.1",
        "Ancient Indian Mathematics & Astronomy Timeline",
        "2,200-year scientific continuum from Sulba Sutras geometry to Kerala School infinite calculus series",
        "\n  ".join(parts),
    )
    return _item(
        "iks-math-astronomy-timeline",
        "sub-iks",
        "sub-iks-u3",
        "IKS-3.1",
        "Ancient Indian Math & Astronomy Timeline",
        "Chronological timeline tracing breakthroughs from Sulba Sutras and Zero/Decimal through Aryabhata, Brahmagupta, Bhaskara II, and Madhava's Kerala School.",
        ["iks", "mathematics", "astronomy", "aryabhata", "madhava", "timeline"],
        svg,
    )


def _d20_iks_ayurveda_tridosha() -> dict:
    parts = []

    # LEFT MAIN PANEL: PANCHAMAHABHUTA -> TRIDOSHA (x=30..616)
    parts.append(f'<rect x="30" y="96" width="586" height="416" rx="14" fill="{PAL["card"]}" stroke="{PAL["moss"]}" stroke-width="1.7"/>')
    parts.append(_pill(136, 108, 374, 24, "AYURVEDA: PANCHAMAHABHUTA -> TRIDOSHA", PAL["moss"], PAL["moss"], "#FFFFFF", 10.5))

    # 5 Elements Row (y=152..224)
    elems = [
        ("Akasha", "Space / Ether", 92, PAL["slate"], PAL["slate_bg"]),
        ("Vayu", "Air / Wind", 206, PAL["slate"], PAL["slate_bg"]),
        ("Agni", "Fire / Heat", 320, PAL["clay"], PAL["clay_bg"]),
        ("Jala", "Water / Fluid", 434, PAL["moss"], PAL["moss_bg"]),
        ("Prithvi", "Earth / Solid", 548, PAL["ochre"], PAL["ochre_bg"]),
    ]
    for nm, sub, ecx, col, bg in elems:
        parts.append(f'<circle cx="{ecx}" cy="186" r="40" fill="{bg}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(_txt(ecx, 183, nm, 12, col, "700", "middle"))
        parts.append(_txt(ecx, 199, sub, 9.5, PAL["ink2"], "500", "middle"))

    # Connecting arrows from 5 elements into 3 doshas
    # Space(92) + Air(206) -> Vata(134)
    parts.append(arrow(92, 226, 118, 286, color=PAL["slate"], marker="arr-slate", width=1.8))
    parts.append(arrow(206, 226, 152, 286, color=PAL["slate"], marker="arr-slate", width=1.8))
    # Fire(320) + Water(434) -> Pitta(323)
    parts.append(arrow(320, 226, 315, 286, color=PAL["clay"], marker="arr-clay", width=1.8))
    parts.append(arrow(434, 226, 345, 286, color=PAL["clay"], marker="arr-clay", width=1.8))
    # Water(434) + Earth(548) -> Kapha(512)
    parts.append(arrow(434, 226, 488, 286, color=PAL["moss"], marker="arr-moss", width=1.8))
    parts.append(arrow(548, 226, 526, 286, color=PAL["moss"], marker="arr-moss", width=1.8))

    # 3 Dosha Cards (y=290..446)
    doshas = [
        ("VATA", "Space + Air", "Movement & Nerves", "Light, dry, mobile", "Seat: Colon & joints", 44, PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]),
        ("PITTA", "Fire + Water", "Metabolism & Heat", "Hot, sharp, intense", "Seat: Stomach & liver", 233, PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
        ("KAPHA", "Water + Earth", "Structure & Immunity", "Heavy, cool, stable", "Seat: Chest & fluids", 422, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
    ]
    for nm, formula, fn, qual, seat, dx, col, bg, bd in doshas:
        parts.append(f'<rect x="{dx}" y="290" width="178" height="156" rx="12" fill="{bg}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(_txt(dx + 89, 316, nm, 15, col, "700", "middle"))
        parts.append(_badge(dx + 24, 326, 130, 22, formula, PAL["card"], bd, PAL["ink"], 10.5))
        parts.append(_txt(dx + 89, 370, fn, 11.2, PAL["ink"], "700", "middle"))
        parts.append(_txt(dx + 89, 394, qual, 10.5, PAL["ink2"], "500", "middle"))
        parts.append(_txt(dx + 89, 416, seat, 10.2, PAL["muted"], "400", "middle"))

    # Bottom Ayurveda Health Definition
    parts.append(f'<rect x="44" y="458" width="556" height="42" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
    parts.append(_txt(322, 483, "Sushruta: Health (Swasthya) = Balance of Tridosha + Agni + Dhatus + Joyful Mind", 11, PAL["ink"], "700", "middle"))

    # RIGHT PANEL: UNANI TIBB 4 HUMORS COMPARISON (x=632..930)
    parts.append(f'<rect x="632" y="96" width="298" height="416" rx="14" fill="{PAL["rail"]}" stroke="{PAL["ochre"]}" stroke-width="1.7"/>')
    parts.append(_pill(664, 108, 234, 24, "UNANI TIBB — 4 AKHLAT (HUMORS)", PAL["ochre"], PAL["ochre"], "#FFFFFF", 10))
    parts.append(_txt(781, 150, "Parallel holistic equilibrium (Mizaj)", 10.8, PAL["ink2"], "600", "middle"))

    humors = [
        ("Dam (Blood)", "Hot & Moist", "Air element • Vitality", PAL["brick"], PAL["brick_bg"]),
        ("Balgham (Phlegm)", "Cold & Moist", "Water element • Lubrication", PAL["slate"], PAL["slate_bg"]),
        ("Safra (Yellow Bile)", "Hot & Dry", "Fire element • Digestion", PAL["ochre"], PAL["ochre_bg"]),
        ("Sauda (Black Bile)", "Cold & Dry", "Earth element • Structure", PAL["moss"], PAL["moss_bg"]),
    ]
    for i, (nm, temp, desc, col, bg) in enumerate(humors):
        hy = 166 + i * 70
        parts.append(f'<rect x="646" y="{hy}" width="270" height="58" rx="10" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.4"/>')
        parts.append(_txt(658, hy + 21, nm, 12, col, "700"))
        parts.append(_badge(820, hy + 7, 86, 20, temp, bg, col, col, 9.5, mono=False))
        parts.append(_txt(658, hy + 44, desc, 10.8, PAL["ink2"], "500"))

    # Bottom bridge note
    parts.append(f'<rect x="646" y="450" width="270" height="50" rx="10" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}"/>')
    parts.append(_txt(781, 471, "Shared AYUSH Principle", 11.2, PAL["moss"], "700", "middle"))
    parts.append(_txt(781, 489, "Treat root imbalance, not just symptoms", 10.4, PAL["ink2"], "500", "middle"))

    svg = wrap_svg(
        "IKS-3.3",
        "Ayurveda Tridosha & Unani Four-Humors Comparison",
        "Five Panchamahabhutas combining into Vata, Pitta & Kapha alongside the Unani Akhlat equilibrium model",
        "\n  ".join(parts),
    )
    return _item(
        "iks-ayurveda-tridosha",
        "sub-iks",
        "sub-iks-u3",
        "IKS-3.3",
        "Ayurveda Tridosha & Unani Humors",
        "Visual synthesis showing how the 5 Panchamahabhutas form Vata, Pitta, and Kapha doshas, compared alongside the 4 Unani humors (Akhlat).",
        ["iks", "ayurveda", "tridosha", "panchamahabhuta", "unani"],
        svg,
    )


# =============================================================================
# PHYSICAL EDUCATION (sub-pt, 4 diagrams)
# =============================================================================

def _d21_pt_sem1_15_10_roadmap() -> dict:
    parts = []

    # Top Title Strip
    parts.append(_pill(256, 98, 448, 26, "FY BCA SEM I — 15-SESSION BASE  •  10-SESSION MANDATORY FLOOR", PAL["moss"], PAL["moss"], "#FFFFFF", 10.8))

    # Main Roadmap Container (y=138..340)
    parts.append(f'<rect x="32" y="138" width="896" height="206" rx="14" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')

    # Zone background bands inside roadmap
    # Sessions 1-10: x=54..634 (10 slots x 58px = 580px)
    # Sessions 11-15: x=634..924 (5 slots x 56px = 280px)
    parts.append(f'<rect x="46" y="168" width="582" height="122" rx="12" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}" stroke-width="1.4"/>')
    parts.append(_txt(337, 190, "MANDATORY BASELINE ZONE  (Sessions 1 – 10  •  Minimum 10 Required)", 11.8, PAL["moss"], "700", "middle"))

    parts.append(f'<rect x="640" y="168" width="274" height="122" rx="12" fill="{PAL["clay_bg"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.4"/>')
    parts.append(_txt(777, 190, "ABSENCE BUFFER  (Max 5 Missed)", 11.5, PAL["clay"], "700", "middle"))

    # Horizontal track spine
    parts.append(f'<line x1="74" y1="240" x2="886" y2="240" stroke="{PAL["border_strong"]}" stroke-width="5"/>')
    parts.append(f'<line x1="74" y1="240" x2="604" y2="240" stroke="{PAL["moss"]}" stroke-width="5"/>')

    # 15 Session Milestone Nodes
    for s in range(1, 16):
        if s <= 10:
            sx = 74 + (s - 1) * 58
            fill, stroke, txtcol = PAL["moss"], "#FFFFFF", "#FFFFFF"
        else:
            sx = 666 + (s - 11) * 54
            fill, stroke, txtcol = PAL["card"], PAL["clay"], PAL["clay"]
        parts.append(f'<circle cx="{sx}" cy="240" r="18" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>')
        parts.append(_txt(sx, 245, f"W{s}", 11, txtcol, "700", "middle", mono=True))
        parts.append(_txt(sx, 275, f"#{s}", 9.5, PAL["moss"] if s <= 10 else PAL["clay"], "700", "middle", mono=True))

    # Threshold vertical dashed cutoff line between 10 and 11
    parts.append(f'<line x1="634" y1="146" x2="634" y2="334" stroke="{PAL["brick"]}" stroke-width="2.4" stroke-dasharray="6,4"/>')
    parts.append(_badge(568, 304, 132, 24, "PASS LINE: 10/15", PAL["brick"], PAL["brick"], "#FFFFFF", 10.2))

    # 3 Bottom Metric Cards (y=360..462)
    stats = [
        ("15 SESSIONS", "Total Sem I Wednesday Base", "Full academic calendar ground block", PAL["slate"], PAL["slate_bg"], PAL["slate_bd"], 32),
        (">= 10 PRESENT", "Mandatory Pass Threshold", "66.7% floor — below 10 = Disqualified", PAL["moss"], PAL["moss_bg"], PAL["moss_bd"], 338),
        ("<= 5 ABSENCES", "Maximum Safety Buffer", "Reserve strictly for illness / exams", PAL["clay"], PAL["clay_bg"], PAL["clay_bd"], 644),
    ]
    for big, title, sub, col, bg, bd, x in stats:
        parts.append(f'<rect x="{x}" y="360" width="284" height="98" rx="12" fill="{bg}" stroke="{col}" stroke-width="1.7"/>')
        parts.append(_txt(x + 142, 392, big, 20, col, "700", "middle", mono=True))
        parts.append(_txt(x + 142, 418, title, 12.2, PAL["ink"], "700", "middle"))
        parts.append(_txt(x + 142, 440, sub, 10.6, PAL["ink2"], "500", "middle"))

    # Bottom compliance rule bar
    parts.append(f'<rect x="32" y="472" width="896" height="38" rx="10" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre_bd"]}"/>')
    parts.append(_txt(480, 495, "ACTION RULE:  Aim for 10 consecutive sessions early in Sem I so unexpected illness or exam clashes never risk P.E. credit.", 11.2, PAL["ink"], "600", "middle"))

    svg = wrap_svg(
        "PT-1.1",
        "Semester I P.E. Attendance Tracker (15 / 10 Rule)",
        "Visual roadmap separating the 10-session mandatory baseline threshold from the 5-absence safety buffer",
        "\n  ".join(parts),
    )
    return _item(
        "pt-sem1-15-10-roadmap",
        "sub-pt",
        "sub-pt-u1",
        "PT-1.1",
        "Semester I P.E. 15/10 Attendance Roadmap",
        "Visual attendance tracker displaying the 15-session Semester I base, 10-session mandatory qualifying threshold, and 5-absence warning buffer.",
        ["pt", "physical-education", "attendance", "roadmap", "sem-1"],
        svg,
    )


def _d22_pt_wednesday_session_flow() -> dict:
    parts = []

    # Top timeline duration bar (50 min total)
    parts.append(f'<rect x="34" y="96" width="180" height="26" rx="8" fill="{PAL["ochre"]}"/>')
    parts.append(_txt(124, 113, "10 MIN (20%)", 10.5, "#FFFFFF", "700", "middle", mono=True))
    parts.append(f'<rect x="220" y="96" width="520" height="26" rx="8" fill="{PAL["moss"]}"/>')
    parts.append(_txt(480, 113, "30 MIN CORE CONDITIONING (60%)", 11, "#FFFFFF", "700", "middle", mono=True))
    parts.append(f'<rect x="746" y="96" width="180" height="26" rx="8" fill="{PAL["slate"]}"/>')
    parts.append(_txt(836, 113, "10 MIN (20%)", 10.5, "#FFFFFF", "700", "middle", mono=True))

    # 3 Phase Cards (y=138..354)
    phases = [
        (
            "PHASE 1 • 10 MIN", "Warm-Up & Mobility",
            ["• 2-lap light ground jog", "• Neck, shoulder & ankle", "  joint rotations", "• Dynamic leg swings &", "  high knees", "• Raises core temp & HR"],
            34, 266, PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]
        ),
        (
            "PHASE 2 • 30 MIN", "Ground Drills & Conditioning",
            ["• Marching & formation drills", "• Calisthenics: push-ups, squats,", "  planks & jumping jacks", "• Shuttle sprints & agility ladders", "• Team sports / Surya Namaskar", "• Builds aerobic & muscular stamina"],
            326, 308, PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]
        ),
        (
            "PHASE 3 • 10 MIN", "Cool-Down & Stretching",
            ["• Slow walking recovery lap", "• Static hamstring, quad &", "  calf stretches (20s hold)", "• Deep breathing / Pranayama", "• Drops heart rate gradually", "• Roll call & attendance sign"],
            660, 266, PAL["slate"], PAL["slate_bg"], PAL["slate_bd"]
        ),
    ]

    for tag, title, bullets, x, w, col, bg, bd in phases:
        parts.append(f'<rect x="{x}" y="138" width="{w}" height="218" rx="14" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<rect x="{x}" y="138" width="{w}" height="32" rx="12" fill="{bg}"/>')
        parts.append(_txt(x + w / 2, 159, tag, 11, col, "700", "middle", mono=True))
        parts.append(_txt(x + w / 2, 194, title, 14, PAL["ink"], "700", "middle"))
        parts.append(f'<line x1="{x+16}" y1="206" x2="{x+w-16}" y2="206" stroke="{PAL["border"]}" stroke-width="1"/>')
        for idx, b in enumerate(bullets):
            parts.append(_txt(x + 18, 228 + idx * 20, b, 11.2, PAL["ink2"], "500"))

    # Arrows between phases
    parts.append(arrow(300, 246, 324, 246, color=PAL["moss"], marker="arr-moss", width=2.4))
    parts.append(arrow(634, 246, 658, 246, color=PAL["slate"], marker="arr-slate", width=2.4))

    # Bottom Compliance Checklist Container (y=376..510)
    parts.append(f'<rect x="34" y="376" width="892" height="134" rx="14" fill="{PAL["rail"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    parts.append(_pill(310, 388, 340, 24, "WEDNESDAY KIT & PROJECT BOOK CHECKLIST", PAL["clay"], PAL["clay"], "#FFFFFF", 10.5))

    checks = [
        ("College Tracksuit", "Approved P.T. T-shirt", "& track pants"),
        ("Sports Footwear", "Laced running shoes", "& cotton socks"),
        ("Hydration & Towel", "1L water bottle &", "personal hand towel"),
        ("P.E. Project Book", "Weekly fitness log,", "yoga & BMI charts"),
        ("Roll Attendance", "Verify signature /", "muster before exit"),
    ]
    for i, (hd, s1, s2) in enumerate(checks):
        cx = 48 + i * 174
        parts.append(f'<rect x="{cx}" y="424" width="162" height="72" rx="10" fill="{PAL["card"]}" stroke="{PAL["clay_bd"]}" stroke-width="1.3"/>')
        parts.append(f'<circle cx="{cx+20}" cy="444" r="8" fill="{PAL["moss"]}"/>')
        parts.append(_txt(cx + 20, 448, "v", 10, "#FFFFFF", "700", "middle", mono=True))
        parts.append(_txt(cx + 34, 448, hd, 11.2, PAL["ink"], "700"))
        parts.append(_txt(cx + 14, 469, s1, 10.4, PAL["ink2"], "500"))
        parts.append(_txt(cx + 14, 485, s2, 10.4, PAL["muted"], "400"))

    svg = wrap_svg(
        "PT-1.2",
        "Wednesday P.T. Session — 3-Phase Protocol & Checklist",
        "Standard 50-minute ground structure (10m Warm-Up -> 30m Conditioning -> 10m Cool-Down) + mandatory kit",
        "\n  ".join(parts),
    )
    return _item(
        "pt-wednesday-session-flow",
        "sub-pt",
        "sub-pt-u1",
        "PT-1.2",
        "Wednesday P.T. 3-Phase Protocol",
        "Three-phase Wednesday Physical Training flow (Warm-Up 10m, Ground Drills 30m, Cool-Down 10m) paired with the mandatory uniform and project book checklist.",
        ["pt", "wednesday-pt", "warmup", "conditioning", "checklist"],
        svg,
    )


def _d23_pt_surya_namaskar_12() -> dict:
    parts = []
    cx, cy = 480, 304

    # Subtle clockwise guide ellipse connecting the 12 postures
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="340" ry="166" fill="none" stroke="{PAL["ochre_bd"]}" stroke-width="2.4" stroke-dasharray="8,6"/>')

    # Center Sun Motif & Legend
    parts.append(f'<circle cx="{cx}" cy="{cy-22}" r="42" fill="{PAL["ochre_bg"]}" stroke="{PAL["ochre"]}" stroke-width="2.2"/>')
    # Subtle sun rays
    for a in range(0, 360, 30):
        rad = math.radians(a)
        x1, y1 = cx + 46 * math.cos(rad), (cy - 22) + 46 * math.sin(rad)
        x2, y2 = cx + 56 * math.cos(rad), (cy - 22) + 56 * math.sin(rad)
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{PAL["ochre"]}" stroke-width="2" stroke-linecap="round"/>')
    parts.append(_txt(cx, cy - 26, "SURYA", 12, PAL["ochre"], "700", "middle", mono=True))
    parts.append(_txt(cx, cy - 10, "NAMASKAR", 11.5, PAL["ink"], "700", "middle"))
    parts.append(_txt(cx, cy + 5, "12 Poses", 10, PAL["muted"], "600", "middle"))

    # Breath legend inside center clear zone (y=342..392)
    parts.append(_txt(cx, cy + 50, "BREATHING CUE KEY (CLOCKWISE 1 -> 12)", 10.2, PAL["ink2"], "700", "middle", mono=True))
    parts.append(_pill(cx - 144, cy + 60, 88, 22, "INHALE", PAL["moss_bg"], PAL["moss"], PAL["moss"], 10))
    parts.append(_pill(cx - 44, cy + 60, 88, 22, "EXHALE", PAL["clay_bg"], PAL["clay"], PAL["clay"], 10))
    parts.append(_pill(cx + 56, cy + 60, 88, 22, "HOLD", PAL["ochre_bg"], PAL["ochre"], PAL["ochre"], 10))

    # 12 Clockwise Pose Cards (168x48 each, zero overlap verified!)
    poses = [
        (1, "Pranamasana", "Prayer Pose", "EXHALE", 396, 94),
        (2, "Hasta Uttanasana", "Raised Arms", "INHALE", 594, 114),
        (3, "Padahastasana", "Forward Bend", "EXHALE", 752, 174),
        (4, "Ashwa Sanchalan", "Equestrian Pose", "INHALE", 760, 258),
        (5, "Dandasana", "Plank / Stick", "EXHALE", 752, 342),
        (6, "Ashtanga Namaskar", "8-Limb Salute", "HOLD", 594, 408),
        (7, "Bhujangasana", "Cobra Pose", "INHALE", 396, 464),
        (8, "Adho Mukha", "Mountain / Dog", "EXHALE", 198, 408),
        (9, "Ashwa Sanchalan", "Equestrian (Opp)", "INHALE", 40, 342),
        (10, "Padahastasana", "Forward Bend", "EXHALE", 32, 258),
        (11, "Hasta Uttanasana", "Raised Arms", "INHALE", 40, 174),
        (12, "Pranamasana", "Prayer Return", "EXHALE", 198, 114),
    ]

    breath_style = {
        "INHALE": (PAL["moss"], PAL["moss_bg"], PAL["moss_bd"]),
        "EXHALE": (PAL["clay"], PAL["clay_bg"], PAL["clay_bd"]),
        "HOLD": (PAL["ochre"], PAL["ochre_bg"], PAL["ochre_bd"]),
    }

    for num, sanskrit, eng, br, x, y in poses:
        col, bg, bd = breath_style[br]
        w, h = 168, 48
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{PAL["card"]}" stroke="{col}" stroke-width="1.6"/>')
        # Number circle on left edge
        parts.append(f'<circle cx="{x+18}" cy="{y+24}" r="12" fill="{col}"/>')
        parts.append(_txt(x + 18, y + 28, str(num), 10.5, "#FFFFFF", "700", "middle", mono=True))
        # Pose text
        parts.append(_txt(x + 36, y + 19, sanskrit, 10.6, PAL["ink"], "700"))
        parts.append(_txt(x + 36, y + 36, eng, 9.8, PAL["muted"], "500"))
        # Breath pill on bottom-right corner
        parts.append(_badge(x + 118, y + 27, 45, 16, br[:3], bg, bd, col, 8.8, mono=True, rx=4))

    svg = wrap_svg(
        "PT-1.3",
        "Surya Namaskar — 12-Step Circular Posture Sequence",
        "Complete Sun Salutation cycle synchronized with Inhale (INH), Exhale (EXH), and Hold (HOL) breathing",
        "\n  ".join(parts),
    )
    return _item(
        "pt-surya-namaskar-12",
        "sub-pt",
        "sub-pt-u1",
        "PT-1.3",
        "Surya Namaskar 12-Step Sequence",
        "Circular 12-step Surya Namaskar posture sequence displaying Sanskrit and English pose names synchronized with inhale, exhale, and hold breathing cues.",
        ["pt", "yoga", "surya-namaskar", "breathing", "postures"],
        svg,
    )


def _d24_pt_fitness_bmi_zones() -> dict:
    parts = []

    # TOP HALF: BMI REFERENCE SCALE (y=98..278)
    parts.append(f'<rect x="32" y="98" width="896" height="182" rx="14" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    parts.append(_txt(52, 126, "1. BODY MASS INDEX (BMI) REFERENCE SCALE", 13.5, PAL["ink"], "700"))
    parts.append(_badge(642, 109, 268, 24, "BMI = Weight (kg) / Height^2 (m^2)", PAL["rail"], PAL["border_strong"], PAL["moss"], 10.5))

    # 4 BMI Color Bands spanning x=52..908 (total 856px)
    bmi_segs = [
        (52, 186, "< 18.5", "UNDERWEIGHT", "Build lean mass", PAL["slate"], PAL["slate_bg"]),
        (244, 244, "18.5 – 24.9", "HEALTHY NORMAL", "Target student zone", PAL["moss"], PAL["moss_bg"]),
        (494, 200, "25.0 – 29.9", "OVERWEIGHT", "Increase cardio", PAL["ochre"], PAL["ochre_bg"]),
        (700, 208, ">= 30.0", "OBESE", "Medical & diet plan", PAL["brick"], PAL["brick_bg"]),
    ]
    for sx, sw, rng, lbl, tip, col, bg in bmi_segs:
        parts.append(f'<rect x="{sx}" y="148" width="{sw}" height="56" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(_txt(sx + sw / 2, 170, rng, 13.5, col, "700", "middle", mono=True))
        parts.append(_txt(sx + sw / 2, 190, lbl, 10.5, PAL["ink"], "700", "middle"))
        parts.append(_txt(sx + sw / 2, 224, tip, 10.5, PAL["muted"], "600", "middle"))

    # BMI Worked Example Strip
    parts.append(f'<rect x="52" y="238" width="856" height="28" rx="8" fill="{PAL["moss_bg"]}" stroke="{PAL["moss_bd"]}"/>')
    parts.append(_txt(480, 256, "WORKED EXAMPLE:   Weight = 64 kg, Height = 1.72 m  ->  BMI = 64 / (1.72 x 1.72) = 21.6 kg/m^2  (Healthy Normal)", 11.2, PAL["moss"], "700", "middle", mono=True))

    # BOTTOM HALF: AEROBIC HEART-RATE TRAINING ZONES (y=296..512)
    parts.append(f'<rect x="32" y="296" width="896" height="216" rx="14" fill="{PAL["card"]}" stroke="{PAL["border_strong"]}" stroke-width="1.5"/>')
    parts.append(_txt(52, 324, "2. AEROBIC HEART-RATE TRAINING ZONES", 13.5, PAL["ink"], "700"))
    parts.append(_badge(598, 307, 312, 24, "Max HR = 220 - Age   (Age 19 -> 201 bpm)", PAL["clay_bg"], PAL["clay_bd"], PAL["clay"], 10.5))

    zones = [
        ("Zone 1 • Warm-Up", "50–60%", "101–121 bpm", "Recovery, walking & mobility", 230, PAL["slate"], PAL["slate_bg"]),
        ("Zone 2 • Fat Burn", "60–70%", "121–141 bpm", "Aerobic base & steady jogging", 310, PAL["moss"], PAL["moss_bg"]),
        ("Zone 3 • Cardio", "70–80%", "141–161 bpm", "Optimal P.T. endurance training", 390, PAL["ochre"], PAL["ochre_bg"]),
        ("Zone 4 • Anaerobic", "80–90%", "161–181 bpm", "Sprint intervals & speed power", 460, PAL["clay"], PAL["clay_bg"]),
    ]

    for i, (zname, pct, bpm, desc, bw, col, bg) in enumerate(zones):
        zy = 342 + i * 40
        parts.append(_txt(52, zy + 20, zname, 11.8, PAL["ink"], "700"))
        parts.append(_badge(194, zy + 4, 64, 24, pct, bg, col, col, 10.2))
        # Track background
        parts.append(f'<rect x="270" y="{zy+6}" width="460" height="20" rx="10" fill="{PAL["rail"]}"/>')
        # Filled intensity bar
        parts.append(f'<rect x="270" y="{zy+6}" width="{bw}" height="20" rx="10" fill="{col}" opacity="0.88"/>')
        parts.append(_txt(280, zy + 20, desc, 10.4, "#FFFFFF", "700"))
        # BPM readout on right
        parts.append(_badge(744, zy + 4, 164, 24, bpm + " (Age 19)", PAL["rail"], PAL["border_strong"], PAL["ink"], 10))

    svg = wrap_svg(
        "PT-1.4",
        "Fitness Assessment — BMI Scale & Heart-Rate Zones",
        "WHO Body Mass Index classification paired with 50%–90% Max Heart Rate aerobic training zones",
        "\n  ".join(parts),
    )
    return _item(
        "pt-fitness-bmi-zones",
        "sub-pt",
        "sub-pt-u1",
        "PT-1.4",
        "BMI Scale & Heart-Rate Training Zones",
        "Dual fitness reference chart featuring the 4-band BMI classification ruler and 50%–90% Max Heart Rate aerobic training zones.",
        ["pt", "bmi", "heart-rate", "fitness", "cardio"],
        svg,
    )


def get_humanities_pt_diagrams() -> list:
    """Return all 24 Humanities & Physical Education SVG diagrams."""
    return [
        # English (8)
        _d01_eng_literary_gleam_matrix(),
        _d02_eng_engine_trouble_arc(),
        _d03_eng_gift_of_magi_irony(),
        _d04_eng_12_tenses_timeline(),
        _d05_eng_modals_ladder(),
        _d06_eng_concord_flowchart(),
        _d07_eng_verbs_taxonomy(),
        _d08_eng_punctuation_map(),
        # Environmental Science (6)
        _d09_evs_multidisciplinary_wheel(),
        _d10_evs_ecological_pyramids(),
        _d11_evs_food_web_cycles(),
        _d12_evs_renewable_vs_nonrenewable(),
        _d13_evs_india_biogeo_hotspots(),
        _d14_evs_conservation_values(),
        # Indian Knowledge System (6)
        _d15_iks_chaturdasha_vidyasthana(),
        _d16_iks_vedic_four_layers(),
        _d17_iks_darshanas_map(),
        _d18_iks_bhakti_sufi_synthesis(),
        _d19_iks_math_astronomy_timeline(),
        _d20_iks_ayurveda_tridosha(),
        # Physical Education (4)
        _d21_pt_sem1_15_10_roadmap(),
        _d22_pt_wednesday_session_flow(),
        _d23_pt_surya_namaskar_12(),
        _d24_pt_fitness_bmi_zones(),
    ]
