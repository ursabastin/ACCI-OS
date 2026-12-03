"""Deterministic v1.3.0 Visual & Structure Injector for ACCI OS.
- Preserves 100% of existing note content verbatim while injecting inline `visual://<id>` figures
  at the exact matching section headings across ALL 28 existing notes.
- Adds formal Concept-Architecture & Complexity structural banners to C Programming (U1-U4)
  and Mathematics / Graph Theory (U1-U4) without altering original text.
- Updates `note-pt-rules` with the exact Semester I 15-base / 10-baseline P.E. rules & visuals.
- Attaches `visualIds` to all 35 Lab Assignments (C, Web, Digital Electronics, Graph Theory).
- Attaches `visualId` to ~35-45 relevant 4-Option MCQs for diagram-assisted practice.
"""
import re


def _inject_after_heading(md: str, heading_pattern: str, visual_id: str, alt: str) -> str:
    """Inserts `![alt](visual://<id>)` cleanly on the line after the first matching heading.
    Idempotent: skips if `visual://<id>` is already present in `md`.
    """
    tag = f"visual://{visual_id}"
    if tag in md:
        return md
    m = re.search(heading_pattern, md, flags=re.MULTILINE | re.IGNORECASE)
    if not m:
        return md + f"\n\n![{alt}]({tag})\n"
    insert_pos = m.end()
    return md[:insert_pos] + f"\n\n![{alt}]({tag})\n" + md[insert_pos:]


# Exact structural header enrichments for C Programming & Graph Theory (prepended cleanly without changing body text)
UNIT_STRUCTURAL_PREFIXES = {
    "note-c-u1": (
        "> **ACCI OS Structural Blueprint (Unit 1):** *Problem Analysis -> Algorithm (Knuth 5 Laws) -> "
        "ANSI Flowchart -> C Compilation Pipeline (`.c -> .i -> .s -> .o -> .exe`) -> Data Types & Operator Precedence.*\n\n"
        "![C Unit 1 Architecture Map](visual://c-unit1-map)\n\n"
    ),
    "note-c-u2": (
        "> **ACCI OS Structural Blueprint (Unit 2):** *Conditional Branching (`if / else-if / switch`) -> "
        "Entry vs Exit Loop Invariants (`for / while` vs `do-while`) -> Nested `(i, j)` Iteration Matrices -> Jump Semantics (`break / continue`).*\n\n"
        "![C Unit 2 Control Structures Map](visual://c-unit2-map)\n\n"
    ),
    "note-c-u3": (
        "> **ACCI OS Structural Blueprint (Unit 3):** *Modular Decomposition -> Call Stack Frame Lifecycle -> "
        "Call-by-Value Isolation -> Recursive Unwinding Trees -> Storage Class Scope & Memory Lifetime (`auto / static / extern / register`).*\n\n"
        "![C Unit 3 Functions and Stack Map](visual://c-unit3-map)\n\n"
    ),
    "note-c-u4": (
        "> **ACCI OS Structural Blueprint (Unit 4):** *Contiguous 1D RAM Addressing (`Base + i*sizeof(T)`) -> "
        "2D Row-Major Linearization -> Array-to-Pointer Function Decay -> Searching (`O(n)`) & Sorting (`O(n^2)`) Pass Traces.*\n\n"
        "![C Unit 4 Arrays and Algorithms Map](visual://c-unit4-map)\n\n"
    ),
    "note-math-u1": (
        "> **ACCI OS Structural Blueprint (Unit 1):** *Formal Graph Tuple `G=(V,E)` -> Degree & Handshaking Proof (`Sum deg = 2|E|`) -> "
        "Havel-Hakimi Verification -> Special Families (`K_n, C_n, W_n, Q_n, K_{m,n}`) -> Adjacency & Incidence Matrix Algebra.*\n\n"
        "![Graph Theory Unit 1 Concept Map](visual://math-unit1-map)\n\n"
    ),
    "note-math-u2": (
        "> **ACCI OS Structural Blueprint (Unit 2):** *Structural Isomorphism Bijections -> Walk / Trail / Path / Cycle Hierarchy -> "
        "Vertex & Edge Connectivity (Cut-Vertices & Bridges) -> Euler/Hamilton Characterization -> Trees (`|E|=n-1`) & Binary Traversals.*\n\n"
        "![Graph Theory Unit 2 Connectivity and Trees Map](visual://math-unit2-map)\n\n"
    ),
    "note-math-u3": (
        "> **ACCI OS Structural Blueprint (Unit 3):** *Graph Exploration (`BFS` FIFO Queue vs `DFS` LIFO Stack) -> "
        "Greedy Spanning Trees (Kruskal Edge-Sort vs Prim Cut-Growth) -> Single-Source Shortest Paths (Dijkstra Relaxation).*\n\n"
        "![Graph Theory Unit 3 Algorithms Map](visual://math-unit3-map)\n\n"
    ),
    "note-math-u4": (
        "> **ACCI OS Structural Blueprint (Unit 4):** *Relational Multi-JOIN Bottleneck -> Native Index-Free Adjacency -> "
        "Labeled Property Graph `(Nodes, Relationships, Labels, Properties)` -> Neo4j Engine & Declarative Cypher CQL.*\n\n"
        "![Graph Theory Unit 4 Graph Databases Map](visual://math-unit4-map)\n\n"
    ),
}


# Per-note heading -> inline visual injection rules (all IDs verified against visual_manifest.json)
NOTE_VISUAL_RULES = {
    "note-c-u1": [
        (r"^##\s+1\.4\b.*$", "c-flowchart-symbols", "Standard ANSI Flowchart Symbols"),
        (r"^##\s+1\.5\b.*$", "c-program-structure", "Annotated Structure of a C Program"),
        (r"^##\s+1\.6\b.*$|^##.*Compil.*$", "c-compilation-pipeline", "C Compilation Pipeline"),
        (r"^##.*Data\s*Type.*$", "c-datatypes-ruler", "C Data Types & Byte Size Ruler"),
        (r"^##.*Operator.*$", "c-operator-precedence", "C Operator Precedence & Associativity Ladder"),
    ],
    "note-c-u2": [
        (r"^##.*Decision.*$|^##.*Branch.*$|^##.*if.*$", "c-ifelse-switch-flow", "if-else vs switch-case Control Flow"),
        (r"^##.*Loop.*$", "c-loops-comparison", "Entry vs Exit Controlled Loops (for, while, do-while)"),
        (r"^##.*Nested.*$", "c-nested-loop-matrix", "Nested Loop Coordinate Matrix"),
        (r"^##.*Jump.*$|^##.*break.*$", "c-break-continue-flow", "break vs continue Control Jump Targets"),
    ],
    "note-c-u3": [
        (r"^##.*Function.*$|^##.*Call.*$", "c-call-stack-frames", "C Function Call Stack Frames"),
        (r"^##.*Recursion.*$", "c-recursion-tree", "Recursion Call & Unwinding Tree"),
        (r"^##.*Storage\s*Class.*$", "c-storage-classes", "C Storage Classes Matrix (auto, static, extern, register)"),
    ],
    "note-c-u4": [
        (r"^##.*1D.*$|^##.*One.*$|^##.*Array.*$", "c-1d-array-memory", "1D Array Contiguous Memory Layout"),
        (r"^##.*2D.*$|^##.*Multi.*$", "c-2d-array-row-major", "2D Array Row-Major RAM Mapping"),
        (r"^##.*Function.*$|^##.*Pass.*$", "c-array-function-decay", "Array Passing & Pointer Decay"),
        (r"^##.*Linear\s*Search.*$|^##.*Search.*$", "c-linear-search-trace", "Linear Search Step-by-Step Trace"),
        (r"^##.*Bubble\s*Sort.*$|^##.*Sort.*$", "c-bubble-sort-passes", "Bubble Sort Pass-by-Pass Swap Diagram"),
        (r"$", "c-struct-vs-union-bridge", "C struct vs union Memory Layout Bridge"),
    ],
    "note-web-u1": [
        (r"^##.*HTML.*$|^##.*Semantic.*$|^##.*Structure.*$", "web-html5-semantic-layout", "HTML5 Semantic Page Layout Wireframe"),
        (r"^##.*Table.*$", "web-html-table-anatomy", "HTML Table rowspan and colspan Anatomy"),
        (r"^##.*Iframe.*$|^##.*Frame.*$", "web-iframe-nesting", "HTML iframe Nesting & Target Navigation"),
    ],
    "note-web-u2": [
        (r"^##.*Form.*$", "web-html5-forms-controls", "HTML5 Form Controls & Validation"),
        (r"^##.*GET.*POST.*$|^##.*HTTP.*$", "web-http-get-vs-post", "HTTP GET vs POST Request Flow"),
    ],
    "note-web-u3": [
        (r"^##.*Selector.*$|^##.*CSS.*$", "web-css-specificity", "CSS Selector Specificity Hierarchy"),
        (r"^##.*Box\s*Model.*$", "web-css-box-model", "CSS Box Model (Content, Padding, Border, Margin)"),
        (r"^##.*Position.*$|^##.*Layout.*$", "web-css-positioning", "CSS Positioning Modes"),
        (r"^##.*Flex.*$|^##.*Anim.*$", "web-css-flexbox-animations", "CSS Flexbox & Keyframe Animations"),
        (r"^##.*Bootstrap.*$", "web-bootstrap-12col-grid", "Bootstrap 12-Column Responsive Grid"),
    ],
    "note-web-u4": [
        (r"^##.*DOM.*$|^##.*Event.*$|^##.*JavaScript.*$", "web-dom-tree-events", "HTML DOM Tree & JavaScript Event Flow"),
        (r"^##.*jQuery.*$", "web-jquery-pipeline", "jQuery Selector-Action Pipeline"),
    ],
    "note-elec-u1": [
        (r"^##.*Number\s*System.*$", "elec-number-systems", "Number System Conversion Wheel"),
        (r"^##.*Complement.*$|^##.*Arithmetic.*$", "elec-twos-complement", "1's and 2's Complement Binary Subtraction"),
        (r"^##.*Gray.*$|^##.*Code.*$", "elec-binary-gray-converter", "Binary to Gray Code Converter Circuit"),
    ],
    "note-elec-u2": [
        (r"^##.*Logic\s*Gate.*$", "elec-logic-gates-atlas", "IEEE Logic Gates Atlas & Truth Tables"),
        (r"^##.*Universal.*$|^##.*NAND.*$", "elec-universal-gates", "Universal Gate Realization (NAND/NOR)"),
        (r"^##.*Morgan.*$|^##.*Boolean.*$", "elec-demorgan-bubbles", "De Morgan's Laws Visual Bubble-Pushing"),
        (r"^##.*K-?Map.*$", "elec-kmap-2-3-var", "2-Variable & 3-Variable K-Map Grouping"),
        (r"^###.*4-Variable.*$|^###.*Worked Example 2.*$", "elec-kmap-4-var-wrap", "4-Variable K-Map Wrap-Around Quads & Don't Cares"),
        (r"$", "elec-ic-74xx-pinouts", "74xx Series DIP IC Pinout Atlas"),
        (r"$", "elec-dip-ic-breadboard", "Physical 74xx DIP IC Hardware Reference"),
    ],
    "note-elec-u3": [
        (r"^##.*Adder.*$", "elec-half-full-adder", "Half Adder & Full Adder Gate Circuits"),
        (r"^###.*Subtractor.*$", "elec-half-full-subtractor", "Half & Full Subtractor Circuits"),
        (r"^##.*Parallel\s*Adder.*$|^##.*Nibble.*$", "elec-nibble-adder-subtractor", "4-Bit Nibble Adder/Subtractor (IC 7483 + 7486)"),
        (r"^##.*Parity.*$", "elec-parity-gen-checker", "4-Bit XOR Parity Generator & Checker"),
        (r"^##.*Multiplexer.*$", "elec-mux-4to1", "4:1 Multiplexer Gate Circuit & Select Table"),
        (r"^###.*Demultiplexer.*$", "elec-demux-1to4", "1:4 Demultiplexer Architecture"),
        (r"^##.*Decoder.*$|^##.*Encoder.*$", "elec-decoder-74138-encoder", "IC 74138 3:8 Decoder & Priority Encoder"),
        (r"^##.*Seven\s*Segment.*$|^##.*7-?Segment.*$|^##.*BCD.*$", "elec-bcd-7segment-7447", "BCD to 7-Segment Display & IC 7447 Pinout"),
        (r"^##.*Comparator.*$", "elec-comparator-7485", "Magnitude Comparator & IC 7485 Cascading"),
        (r"$", "elec-7seg-display-real", "Physical 7-Segment LED Display Reference"),
    ],
    "note-math-u1": [
        (r"^##\s+1\.\s+Fundamental.*$", "math-graph-anatomy", "Graph Anatomy, Degrees & Special Features"),
        (r"^###\s+Graph\s+Classification.*$", "math-graph-taxonomy", "Graph Classification Taxonomy"),
        (r"^##\s+2\.\s+Vertex\s+Degree.*$", "math-handshaking-proof", "Handshaking Lemma & Odd-Degree Proof"),
        (r"^####\s+Worked\s+Examples.*$", "math-havel-hakimi-trace", "Havel-Hakimi Degree-Sequence Verification"),
        (r"^##\s+3\.\s+Special\s+Types.*$", "math-special-graphs", "Special Graph Families (K_n, C_n, W_n, Q_3, K_{2,3})"),
        (r"^###\s+Bipartite.*$", "math-bipartite-2color", "Bipartite 2-Coloring vs Odd Cycle Conflict"),
        (r"^##\s+4\.\s+Subgraphs.*$", "math-subgraphs-complement", "Subgraphs & Complement Graph G-bar"),
        (r"^##\s+5\.\s+Matrix.*$", "math-adj-incidence-matrix", "Adjacency Matrix vs Incidence Matrix Mapping"),
    ],
    "note-math-u2": [
        (r"^##.*Isomorphism.*$", "math-isomorphism-bijection", "Graph Isomorphism Vertex Bijection"),
        (r"^##.*Walk.*$|^##.*Connected.*$", "math-walk-trail-path-cycle", "Walk, Trail, Path & Cycle Comparison"),
        (r"^##.*Cut.*$|^##.*Bridge.*$", "math-cut-vertex-bridge", "Cut-Vertex (Articulation Point) & Cut-Edge (Bridge)"),
        (r"^##.*Euler.*$|^##.*Hamilton.*$", "math-euler-hamilton-konigsberg", "Konigsberg Bridges, Eulerian & Hamiltonian Graphs"),
        (r"^##.*Tree.*$", "math-trees-properties", "Trees, Rooted Trees & Binary Tree Properties"),
        (r"^###.*Traversal.*$|^##.*Binary.*$", "math-tree-traversals", "Binary Tree Preorder, Inorder & Postorder Traversals"),
    ],
    "note-math-u3": [
        (r"^##.*BFS.*$|^##.*DFS.*$|^##.*Traversal.*$", "math-bfs-vs-dfs", "BFS Queue vs DFS Stack Traversal"),
        (r"^##.*Kruskal.*$", "math-kruskal-mst-trace", "Kruskal's Minimum Spanning Tree Trace"),
        (r"^##.*Prim.*$", "math-prim-mst-trace", "Prim's Minimum Spanning Tree Trace"),
        (r"^##.*Dijkstra.*$|^##.*Shortest.*$", "math-dijkstra-trace", "Dijkstra's Shortest Path Relaxation Trace"),
    ],
    "note-math-u4": [
        (r"^##\s+1\.\s+Why\s+Graph.*$", "math-rdbms-vs-neo4j", "RDBMS Multi-JOIN vs Native Neo4j Traversal"),
        (r"^##\s+2\.\s+The\s+Labeled.*$|^##\s+4\.\s+Essential\s+Cypher.*$", "math-neo4j-lpg-cypher", "Neo4j Labeled Property Graph & Cypher CQL"),
    ],
    "note-eng-lit": [
        (r"^##\s+Quick\s+Master.*$", "eng-literary-gleam-matrix", "Literary Gleam Master 4-Text Matrix"),
        (r"^##\s+1\.\s+Prose\s+1.*$", "eng-engine-trouble-scene", "Engine Trouble — Malgudi Road Engine & Elephant"),
        (r"^###\s+Plot\s+Summary\s+\(Stage.*$", "eng-steam-road-roller", "Engine Trouble — A Real Vintage Steam Road-Roller"),
        (r"^###\s+Plot\s+Summary\s+\(Stage.*$", "eng-engine-trouble-arc", "Engine Trouble Comic Plot Arc"),
        (r"^###\s+Character\s+Sketches$", "eng-temple-elephant-real", "Engine Trouble — The Hired Temple Elephant"),
        (r"^###\s+Key\s+Glossary\s+Words$", "eng-malgudi-town-street", "Engine Trouble — Setting & Mood of Malgudi"),
        (r"^##\s+2\.\s+Prose\s+2.*$", "eng-magi-ny-winter", "The Gift of the Magi — 1905 New York Christmas Eve Mood"),
        (r"^##\s+2\.\s+Prose\s+2.*$", "eng-gift-of-magi-scene", "The Gift of the Magi — Heirloom Watch & Sacrifice"),
        (r"^###\s+Plot\s+Summary$", "eng-magi-pocket-watch", "The Gift of the Magi — Jim's Heirloom Gold Watch"),
        (r"^###\s+Plot\s+Summary$", "eng-magi-tortoise-combs", "The Gift of the Magi — Jeweled Tortoise-Shell Combs"),
        (r"^###\s+Key\s+Themes\s+&\s+Literary\s+Devices$", "eng-gift-of-magi-irony", "The Gift of the Magi Dramatic Irony Duality"),
        (r"^##\s+3\.\s+Poetry\s+1.*$", "eng-red-red-rose-scene", "A Red, Red Rose — Robert Burns Bookplate"),
        (r"^###\s+Stanza-by-Stanza\s+Analysis$", "eng-rose-dew-macro", "A Red, Red Rose — 'Newly Sprung in June'"),
        (r"^###\s+Form,\s+Rhyme\s+&\s+Poetic\s+Devices.*$", "eng-scottish-highland-sea", "A Red, Red Rose — 'Till a' the Seas Gang Dry'"),
        (r"^###\s+Scots-to-English\s+Glossary$", "eng-hourglass-sands", "A Red, Red Rose — 'While the Sands o' Life Shall Run'"),
        (r"^##\s+4\.\s+Poetry\s+2.*$", "eng-banyan-tree-scene", "The Felling of The Banyan Tree — Ancient Aerial Roots"),
        (r"^###\s+Structured\s+Summary\s+&\s+Progression$", "eng-banyan-house-courtyard", "The Felling of The Banyan Tree — Ancestral Baroda House"),
        (r"^###\s+Core\s+Themes$", "eng-felled-tree-rings", "The Felling of The Banyan Tree — Two Hundred Years of Rings"),
        (r"^###\s+Poetic\s+Devices\s+&\s+Imagery$", "eng-mumbai-concrete-skyline", "The Felling of The Banyan Tree — Moving to Concrete Mumbai"),
    ],
    "note-eng-grammar": [
        (r"^##.*Verb.*$|^#.*English.*$", "eng-verbs-taxonomy", "English Verbs Taxonomy Tree"),
        (r"^##.*Modal.*$", "eng-modals-ladder", "Modal Verbs Strength Ladder"),
        (r"^##.*Concord.*$|^##.*Agreement.*$", "eng-concord-flowchart", "Subject-Verb Concord Decision Flowchart"),
        (r"^##.*Tense.*$", "eng-12-tenses-timeline", "12-Tense Visual Timeline Matrix"),
        (r"^##.*Punctuation.*$", "eng-punctuation-map", "Punctuation Quick-Reference Map"),
    ],
    # EVS notes are cleanly transformed & populated with 34+ real-world visuals by evs_visual_chapters.py!
    "note-iks-u1": [
        (r"^##\s+3\.\s+Organization.*$", "iks-chaturdasha-vidyasthana", "Chaturdasha Vidyasthana — 14 Abodes of Knowledge"),
        (r"^###\s+Four\s+Structural.*$", "iks-vedic-four-layers", "Four Structural Layers of the Vedas"),
        (r"^##\s+5\.\s+Oral.*$", "iks-nalanda-heritage", "Nalanda Mahavihara Heritage Ruins"),
    ],
    "note-iks-u2": [
        (r"^##\s+2\.\s+Vedic\s+Philosophy.*$", "iks-darshanas-map", "6 Orthodox (Shad-Darshana) vs 3 Heterodox Systems"),
        (r"^##\s+4\.\s+Sufi.*$", "iks-bhakti-sufi-synthesis", "Medieval Bhakti-Sufi Regional Traditions"),
    ],
    "note-iks-u3": [
        (r"^##\s+1\.\s+Astronomy.*$", "iks-math-astronomy-timeline", "Ancient Indian Mathematics & Astronomy Timeline"),
        (r"^###\s+Three\s+Pillar.*$", "iks-jantar-mantar", "Jantar Mantar Jaipur — Samrat Yantra"),
        (r"^##\s+2\.\s+Traditional\s+Medicine.*$", "iks-ayurveda-tridosha", "Ayurveda Panchamahabhuta & Tridosha Balance Wheel"),
        (r"^##\s+3\.\s+Architecture.*$", "iks-rani-ki-vav-stepwell", "Rani ki Vav Stepwell Water Architecture"),
        (r"^##\s+3\.\s+Architecture.*$", "iks-indus-urban-grid", "Indus-Sarasvati Urban Planning & Hydraulics"),
        (r"^##\s+4\.\s+Indian\s+Textiles.*$", "iks-indian-textiles-loom", "Traditional Indian Handloom & Natural-Dye Textiles"),
        (r"^##\s+5\.\s+Ancient\s+Indian\s+Metallurgy.*$", "iks-iron-pillar-delhi", "Iron Pillar of Delhi — Rust-Resistant Metallurgy"),
    ],
}


# Lab visual references mapped by (subjectId, assignmentNo) -> list of visualIds
LAB_VISUAL_MAP = {
    ("sub-c", 1): ["c-program-structure", "c-datatypes-ruler", "c-operator-precedence"],
    ("sub-c", 2): ["c-ifelse-switch-flow", "c-flowchart-symbols"],
    ("sub-c", 3): ["c-ifelse-switch-flow", "c-break-continue-flow"],
    ("sub-c", 4): ["c-loops-comparison", "c-break-continue-flow"],
    ("sub-c", 5): ["c-nested-loop-matrix", "c-loops-comparison"],
    ("sub-c", 6): ["c-unit3-map", "c-call-stack-frames"],
    ("sub-c", 7): ["c-call-stack-frames", "c-storage-classes"],
    ("sub-c", 8): ["c-recursion-tree", "c-call-stack-frames"],
    ("sub-c", 9): ["c-1d-array-memory", "c-array-function-decay", "c-linear-search-trace", "c-bubble-sort-passes"],
    ("sub-c", 10): ["c-2d-array-row-major", "c-1d-array-memory"],
    ("sub-web", 1): ["web-html5-semantic-layout"],
    ("sub-web", 2): ["web-html-table-anatomy"],
    ("sub-web", 3): ["web-iframe-nesting"],
    ("sub-web", 4): ["web-html5-forms-controls", "web-http-get-vs-post"],
    ("sub-web", 5): ["web-css-box-model", "web-css-specificity", "web-css-positioning", "web-css-flexbox-animations"],
    ("sub-web", 6): ["web-bootstrap-12col-grid"],
    ("sub-web", 7): ["web-dom-tree-events"],
    ("sub-web", 8): ["web-jquery-pipeline", "web-dom-tree-events"],
    ("sub-elec", 1): ["elec-logic-gates-atlas", "elec-ic-74xx-pinouts", "elec-dip-ic-breadboard"],
    ("sub-elec", 2): ["elec-binary-gray-converter", "elec-kmap-2-3-var", "elec-kmap-4-var-wrap"],
    ("sub-elec", 3): ["elec-half-full-adder", "elec-half-full-subtractor"],
    ("sub-elec", 4): ["elec-nibble-adder-subtractor", "elec-twos-complement"],
    ("sub-elec", 5): ["elec-parity-gen-checker", "elec-logic-gates-atlas"],
    ("sub-elec", 6): ["elec-mux-4to1", "elec-demux-1to4"],
    ("sub-elec", 7): ["elec-bcd-7segment-7447", "elec-decoder-74138-encoder", "elec-7seg-display-real"],
    ("sub-elec", 8): ["elec-decoder-74138-encoder", "elec-comparator-7485"],
    ("sub-math", 1): ["math-graph-anatomy", "math-special-graphs", "math-handshaking-proof"],
    ("sub-math", 2): ["math-adj-incidence-matrix", "math-subgraphs-complement"],
    ("sub-math", 3): ["math-isomorphism-bijection", "math-walk-trail-path-cycle", "math-cut-vertex-bridge"],
    ("sub-math", 4): ["math-trees-properties", "math-tree-traversals"],
    ("sub-math", 5): ["math-kruskal-mst-trace", "math-unit3-map"],
    ("sub-math", 6): ["math-prim-mst-trace", "math-unit3-map"],
    ("sub-math", 7): ["math-dijkstra-trace", "math-unit3-map"],
    ("sub-math", 8): ["math-bfs-vs-dfs", "math-unit3-map"],
    ("sub-math", 9): ["math-bfs-vs-dfs", "math-tree-traversals"],
}


# Keyword-based Visual MCQ enrichment (attaches up to 2 curated diagram references per concept across the 1,040 MCQs)
MCQ_VISUAL_MATCHERS = [
    ("sub-elec", r"k-?map|karnaugh", "elec-kmap-4-var-wrap"),
    ("sub-elec", r"half adder|full adder", "elec-half-full-adder"),
    ("sub-elec", r"7483|nibble|parallel adder", "elec-nibble-adder-subtractor"),
    ("sub-elec", r"7447|seven[\s-]segment|7[\s-]segment", "elec-bcd-7segment-7447"),
    ("sub-elec", r"multiplexer|\bmux\b", "elec-mux-4to1"),
    ("sub-elec", r"demultiplexer|\bdemux\b", "elec-demux-1to4"),
    ("sub-elec", r"7400|7404|7408|7432|7486|pin\s*(7|14)", "elec-ic-74xx-pinouts"),
    ("sub-elec", r"de\s*morgan", "elec-demorgan-bubbles"),
    ("sub-elec", r"gray\s*code", "elec-binary-gray-converter"),
    ("sub-elec", r"parity", "elec-parity-gen-checker"),
    ("sub-elec", r"universal\s*gate|nand\s*only", "elec-universal-gates"),
    ("sub-elec", r"74138|decoder|encoder", "elec-decoder-74138-encoder"),
    ("sub-math", r"handshaking|odd\s*degree", "math-handshaking-proof"),
    ("sub-math", r"adjacency\s*matrix|incidence\s*matrix", "math-adj-incidence-matrix"),
    ("sub-math", r"isomorph", "math-isomorphism-bijection"),
    ("sub-math", r"bridge|cut[\s-]edge|cut[\s-]vertex|articulation", "math-cut-vertex-bridge"),
    ("sub-math", r"bipartite|odd\s*cycle", "math-bipartite-2color"),
    ("sub-math", r"kruskal", "math-kruskal-mst-trace"),
    ("sub-math", r"prim'?s", "math-prim-mst-trace"),
    ("sub-math", r"dijkstra", "math-dijkstra-trace"),
    ("sub-math", r"\bbfs\b|\bdfs\b|breadth[\s-]first|depth[\s-]first", "math-bfs-vs-dfs"),
    ("sub-math", r"neo4j|cypher|property\s*graph", "math-neo4j-lpg-cypher"),
    ("sub-math", r"inorder|preorder|postorder|binary\s*tree", "math-tree-traversals"),
    ("sub-c", r"flowchart|diamond|parallelogram", "c-flowchart-symbols"),
    ("sub-c", r"preprocessor|linker|compiler|assembler", "c-compilation-pipeline"),
    ("sub-c", r"do[\s-]while|entry[\s-]controlled|exit[\s-]controlled", "c-loops-comparison"),
    ("sub-c", r"recursion|call\s*stack|base\s*case", "c-recursion-tree"),
    ("sub-c", r"storage\s*class|\bstatic\b|\bextern\b|\bregister\b", "c-storage-classes"),
    ("sub-c", r"row[\s-]major|2d\s*array", "c-2d-array-row-major"),
    ("sub-c", r"bubble\s*sort", "c-bubble-sort-passes"),
    ("sub-web", r"box\s*model|padding|margin|border[\s-]box", "web-css-box-model"),
    ("sub-web", r"bootstrap|12[\s-]column", "web-bootstrap-12col-grid"),
    ("sub-web", r"\bget\b.*\bpost\b|form\s*method", "web-http-get-vs-post"),
    ("sub-web", r"\bdom\b|document\s*object", "web-dom-tree-events"),
    ("sub-web", r"jquery|\$\(", "web-jquery-pipeline"),
    ("sub-evs", r"10%\s*law|energy\s*pyramid|lindeman", "evs-ecological-pyramids"),
    ("sub-evs", r"western\s*ghats|hotspot", "evs-india-biogeo-hotspots"),
    ("sub-evs", r"in[\s-]situ|ex[\s-]situ", "evs-conservation-values"),
    ("sub-iks", r"chaturdasha|14\s*abodes|vedanga", "iks-chaturdasha-vidyasthana"),
    ("sub-iks", r"tridosha|vata|pitta|kapha|ayurveda", "iks-ayurveda-tridosha"),
    ("sub-iks", r"darshana|nyaya|sankhya|charvaka", "iks-darshanas-map"),
]


def enhance_notes_with_visuals(notes: list) -> list:
    for n in notes:
        nid = n["id"]
        md = n["markdownBody"]

        # Update note-pt-rules explicitly with the strictly in-syllabus Semester I 15-base / 10-baseline P.E. rules & visuals
        if nid == "note-pt-rules":
            pt_addition = (
                "\n\n---\n\n"
                "## Semester I Attendance Rule (Base 15 / Qualifying Baseline 10)\n\n"
                "| Metric | Semester I Standard | Notes |\n"
                "| :--- | :---: | :--- |\n"
                "| **Total Semester I P.E. Sessions (Base)** | **15** | Full Semester I schedule |\n"
                "| **Mandatory Qualifying Baseline** | **10** | Minimum required to pass Semester I P.E. |\n"
                "| **Maximum Absences Buffer** | **5** | Missing more than 5 sessions puts baseline at risk |\n\n"
                "![Semester I P.E. 15-Base / 10-Baseline Roadmap](visual://pt-sem1-15-10-roadmap)\n\n"
                "![Official FY P.E. Compliance Checklist](visual://pt-official-requirements)\n\n"
                "![Wednesday College Ground — Compulsory FY P.E. Sessions](visual://pt-college-ground-real)\n"
            )
            if "visual://pt-sem1-15-10-roadmap" not in md:
                md = md + pt_addition
            n["markdownBody"] = md
            continue

        # Inject structural architecture banner right after the H1 line for C & Math units (preserving 100% of body)
        if nid in UNIT_STRUCTURAL_PREFIXES and UNIT_STRUCTURAL_PREFIXES[nid].strip()[:30] not in md:
            h1_match = re.search(r"^#\s+.*$", md, flags=re.MULTILINE)
            if h1_match:
                pos = h1_match.end()
                md = md[:pos] + "\n\n" + UNIT_STRUCTURAL_PREFIXES[nid] + md[pos:].lstrip("\n")
            else:
                md = UNIT_STRUCTURAL_PREFIXES[nid] + md

        # Inject inline visuals at exact matching section headings
        for pat, vid, alt in NOTE_VISUAL_RULES.get(nid, []):
            md = _inject_after_heading(md, pat, vid, alt)

        n["markdownBody"] = md
    return notes


def attach_lab_visuals(lab_assignments: list) -> list:
    for lab in lab_assignments:
        key = (lab["subjectId"], lab["assignmentNo"])
        if key in LAB_VISUAL_MAP:
            lab["visualIds"] = list(LAB_VISUAL_MAP[key])
    return lab_assignments


def attach_mcq_visuals(mcq_questions: list) -> list:
    """Attaches curated visualId references to matching 4-option questions (capped at 2 per diagram so
    the quiz stays balanced and genuinely diagram-assisted without repeating one image too often)."""
    counts = {}
    for q in mcq_questions:
        if q.get("visualId"):
            continue
        sid = q.get("subjectId")
        hay = f"{q.get('questionText', '')} {q.get('explanation', '')}"
        for m_sid, pat, vid in MCQ_VISUAL_MATCHERS:
            if sid != m_sid:
                continue
            if counts.get(vid, 0) >= 2:
                continue
            if re.search(pat, hay, flags=re.IGNORECASE):
                q["visualId"] = vid
                counts[vid] = counts.get(vid, 0) + 1
                break
    return mcq_questions
