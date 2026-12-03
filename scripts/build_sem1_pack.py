import json
import os
import re
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from sem1_content.notes_c_web import NOTES_C_WEB
from sem1_content.notes_elec_math_iks import NOTES_ELEC_MATH_IKS
from sem1_content.notes_c_math_deep import NOTES_C_MATH_DEEP
from sem1_content.evs_visual_chapters import transform_evs_note
from sem1_content.mcqs_c_web import BANKS_C_WEB, MCQS_C_WEB
from sem1_content.mcqs_elec_math import BANKS_ELEC_MATH, MCQS_ELEC_MATH
from sem1_content.mcqs_evs_eng_iks_pt import BANKS_EVS_ENG_IKS_PT, MCQS_EVS_ENG_IKS_PT
from v13_visuals.visual_injector import (
    attach_lab_visuals,
    attach_mcq_visuals,
    enhance_notes_with_visuals,
)

ROOT = r"c:\Users\ursabastin\OneDrive\Documents\Infograph\Academics (BCA Science)"
SYL_DIR = os.path.join(ROOT, "Syllabus_Verbatim")
EVS_DIR = os.path.join(ROOT, "VEC_EVS_Verbatim")
OUT_JSON = os.path.join(ROOT, "bca-tracker-app", "packages", "core", "src", "seeds", "sem1_fy.json")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

NOW = 1796220000000  # deterministic seed timestamp
DEV = "seed-pack-v1"
SEM_ID = "sem-fy-1"


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def parse_units_and_topics(section_text: str, subject_id: str):
    units = []
    topics = []
    cur_unit_id = None
    unit_idx = 0
    cur_topic = None

    def flush_topic():
        nonlocal cur_topic
        if cur_topic:
            cur_topic["verbatimText"] = re.sub(r"\s+", " ", cur_topic["verbatimText"]).strip()
            topics.append(cur_topic)
            cur_topic = None

    for raw_line in section_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("<!--"):
            continue
        if re.match(r"^(Reference Books|Text Book|Practical Assignments|Assignments of|Course Objectives|Learning Outcomes|Prerequisites)", line, re.I):
            flush_topic()
            if re.match(r"^(Reference Books|Text Book|Practical Assignments)", line, re.I):
                break
            continue

        um = re.match(r"^Unit\s*(\d+)\s*:\s*(.+?)\s+(\d+)\s*$", line, re.I)
        if um:
            flush_topic()
            unit_idx += 1
            unum = int(um.group(1))
            cur_unit_id = f"{subject_id}-u{unum}"
            units.append({
                "id": cur_unit_id,
                "subjectId": subject_id,
                "unitNumber": unum,
                "title": um.group(2).strip(),
                "allocatedHours": int(um.group(3)),
                "sortOrder": unit_idx,
                "updatedAt": NOW,
                "deviceId": DEV,
                "deletedAt": None,
            })
            continue

        tm = re.match(r"^(\d+\.\d+)\.?\s+(.+)$", line)
        if tm and cur_unit_id:
            flush_topic()
            tcode = tm.group(1)
            cur_topic = {
                "id": f"{subject_id}-t-{tcode.replace('.', '-')}",
                "unitId": cur_unit_id,
                "subjectId": subject_id,
                "topicCode": tcode,
                "verbatimText": tm.group(2).strip(),
                "status": "not_started",
                "confidence": 1,
                "lastRevisedAt": None,
                "updatedAt": NOW,
                "deviceId": DEV,
                "deletedAt": None,
            }
            continue

        if cur_topic:
            cur_topic["verbatimText"] += " " + line

    flush_topic()
    return units, topics


fy_text = read_text(os.path.join(SYL_DIR, "01_FY_BCA_Science_NEP_2024_Verbatim.md"))
gt_text = read_text(os.path.join(SYL_DIR, "09_MTC-111-TH_Graph_Theory_Official_Syllabus_Verbatim.md"))

c_sec = fy_text[fy_text.index("CA-111-TH: Problem Solving"):fy_text.index("CA-112-PR: Practical")]
elc_sec = fy_text[fy_text.index("ELC-113-TH: Principle"):fy_text.index("ELC-114-PR: Practical")]
web_sec = fy_text[fy_text.index("SEC-111-CA: Basics of Web"):fy_text.index("CA-161-TH: Advanced")]

subjects = [
    {
        "id": "sub-c",
        "semesterId": SEM_ID,
        "courseCode": "CA-111-TH",
        "practicalCode": "CA-112-PR",
        "title": "Problem Solving using Computer and C Programming",
        "shortName": "C Programming",
        "category": "Major",
        "creditsTheory": 2,
        "creditsPractical": 2,
        "teacherName": "Ms. Suvarna Shitole",
        "classroom": "CS 07 / BCA Circular Bldg",
        "colorHex": "#3B82F6",
        "isGraded": True,
        "workbookScaleMax": 15,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-web",
        "semesterId": SEM_ID,
        "courseCode": "SEC-101-CA",
        "practicalCode": "SEC-101-CA",
        "title": "Basics of Web Designing",
        "shortName": "Web Designing",
        "category": "SEC",
        "creditsTheory": 1,
        "creditsPractical": 1,
        "teacherName": "Ms. Rutuja Wable",
        "classroom": "CS 07 / BCA Circular Bldg",
        "colorHex": "#F97316",
        "isGraded": True,
        "workbookScaleMax": 5,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-elec",
        "semesterId": SEM_ID,
        "courseCode": "ELC-113-TH",
        "practicalCode": "ELC-114-PR",
        "title": "Principle of Digital Electronics",
        "shortName": "Digital Electronics",
        "category": "Minor",
        "creditsTheory": 2,
        "creditsPractical": 2,
        "teacherName": "Vikram Gavhane",
        "classroom": "CS 07 / Electronics Lab",
        "colorHex": "#EAB308",
        "isGraded": True,
        "workbookScaleMax": 10,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-math",
        "semesterId": SEM_ID,
        "courseCode": "MTC-111-TH",
        "practicalCode": "MTC-112-PR",
        "title": "Graph Theory",
        "shortName": "Graph Theory",
        "category": "Minor",
        "creditsTheory": 2,
        "creditsPractical": 2,
        "teacherName": "Akshay Shelke",
        "classroom": "CS 07",
        "colorHex": "#8B5CF6",
        "isGraded": True,
        "workbookScaleMax": 10,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-eng",
        "semesterId": SEM_ID,
        "courseCode": "AEC-101-ENG",
        "title": "English (Literary Gleam & Grammar)",
        "shortName": "English",
        "category": "AEC",
        "creditsTheory": 2,
        "creditsPractical": 0,
        "teacherName": "Sudhakar Ahire",
        "classroom": "CS 07",
        "colorHex": "#F43F5E",
        "isGraded": True,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-evs",
        "semesterId": SEM_ID,
        "courseCode": "VEC-101-SCI",
        "title": "Environmental Science",
        "shortName": "EVS",
        "category": "VEC",
        "creditsTheory": 2,
        "creditsPractical": 0,
        "teacherName": "Dr. Sonawane Surashri S.",
        "classroom": "Common Lecture",
        "colorHex": "#10B981",
        "isGraded": True,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-iks",
        "semesterId": SEM_ID,
        "courseCode": "GEN-100-IKS",
        "title": "Foundation Course in Indian Knowledge System",
        "shortName": "IKS",
        "category": "IKS",
        "creditsTheory": 2,
        "creditsPractical": 0,
        "teacherName": "Bharatvidya-BORI Portal",
        "classroom": "Online Portal (114 Lessons)",
        "colorHex": "#D97706",
        "isGraded": True,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    {
        "id": "sub-pt",
        "semesterId": SEM_ID,
        "courseCode": "PE-FY-PT",
        "title": "Physical Education (Compulsory P.T.)",
        "shortName": "Physical Ed (PT)",
        "category": "PT",
        "creditsTheory": 0,
        "creditsPractical": 0,
        "teacherName": "Dept. of Physical Education",
        "classroom": "College Ground (Every Wednesday)",
        "colorHex": "#14B8A6",
        "isGraded": False,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
]

units = []
topics = []
for sec, sid in [(c_sec, "sub-c"), (web_sec, "sub-web"), (elc_sec, "sub-elec"), (gt_text, "sub-math")]:
    u, t = parse_units_and_topics(sec, sid)
    units.extend(u)
    topics.extend(t)

# Add English, EVS, IKS, and Wednesday PT units/topics verbatim from official syllabi
extra_units_topics = [
    # English
    ("sub-eng", 1, "Prose (Literary Gleam)", 10, [
        ("1.1", "Engine Trouble — R. K. Narayan (Text, Glossary, Themes, Irony & ISA Exercises)"),
        ("1.2", "The Gift of the Magi — O. Henry (Text, Glossary, Character Sketch of Della, Twist & ISA Exercises)"),
    ]),
    ("sub-eng", 2, "Poetry (Literary Gleam)", 8, [
        ("2.1", "A Red, Red Rose — Robert Burns (Similes, Hyperbole, Glossary & ISA Exercises)"),
        ("2.2", "The Felling of The Banyan Tree — Dilip Chitre (Metaphor, Symbolism, Glossary & ISA Exercises)"),
    ]),
    ("sub-eng", 3, "Grammar (Verbs, Concord, Tenses & Punctuation)", 12, [
        ("3.1", "Regular and Irregular Verbs (Ch. 3.1 + Exercise 3)"),
        ("3.2", "Auxiliary Verbs — Primary (be, do, have) and Modal Auxiliaries (Ch. 3.2 + Exercise 4)"),
        ("3.3", "Subject-Verb Concord & 12-Tense Syntactical Matrix"),
        ("3.4", "Punctuation — Commas, Colon, Semi-colon, Full Stops, ?, !, Apostrophes & Capitalisation (Ch. 4 + Exercises 1–2)"),
    ]),
    # EVS
    ("sub-evs", 1, "Introduction to Environmental Studies", 2, [
        ("1.1", "Multidisciplinary nature of environmental studies"),
        ("1.2", "Scope and importance; Concept of sustainability and sustainable development"),
    ]),
    ("sub-evs", 2, "Ecosystems", 8, [
        ("2.1", "What is an ecosystem? Structure and function of ecosystem; Energy flow: food chains, food webs and ecological succession"),
        ("2.2", "Case studies: a) Forest ecosystem, b) Grassland ecosystem, c) Desert ecosystem"),
        ("2.3", "Case studies: d) Aquatic ecosystems (ponds, streams, lakes, rivers, oceans, estuaries)"),
    ]),
    ("sub-evs", 3, "Natural Resources: Renewable and Non-renewable Resources", 10, [
        ("3.1", "Land resources and land use change; Land degradation, soil erosion and desertification"),
        ("3.2", "Deforestation: Causes and impacts due to mining, dam building on environment, forests, biodiversity and tribal populations"),
        ("3.3", "Water: Use and over-exploitation of surface and ground water, floods, droughts, conflicts over water (international and inter-state)"),
        ("3.4", "Energy resources: Renewable and non-renewable energy sources, use of alternate energy sources, growing energy needs, case studies"),
    ]),
    ("sub-evs", 4, "Biodiversity and Conservation", 10, [
        ("4.1", "Levels of biological diversity: genetic, species and ecosystem diversity; Biogeographic zones of India; Biodiversity patterns and global biodiversity hot spots"),
        ("4.2", "India as a mega-biodiversity nation; Endangered and endemic species of India"),
        ("4.3", "Threats to biodiversity: Habitat loss, poaching of wildlife, man-wildlife conflicts, biological invasions; Conservation of biodiversity: In-situ and Ex-situ conservation"),
        ("4.4", "Ecosystem and biodiversity services: Ecological, economic, social, ethical, aesthetic and informational value"),
    ]),
    # IKS
    ("sub-iks", 1, "Indian Knowledge System – An Introduction", 10, [
        ("1.1", "What is IKS? Why do we need IKS? Organization, Historicity & Salient aspects of IKS"),
    ]),
    ("sub-iks", 2, "Indian Philosophical Systems", 10, [
        ("2.1", "An introduction to philosophical systems: Vedic, Lokayat, Buddhist, Jain, Sufi-Bhakti Philosophy"),
    ]),
    ("sub-iks", 3, "Introduction to Development of Sciences and Technology", 10, [
        ("3.1", "Astronomy (Aryabhatta, Varahamihira, Sawai Jaisingh) & Medicine (Ayurveda and Yunani)"),
        ("3.2", "Architecture & Urban Planning, Textiles (Silks, Cotton, weaving, dyeing, printing) & Metallurgy (Copper, Iron, Bronze and alloys)"),
    ]),
    # Wednesday Physical Education (PT)
    ("sub-pt", 1, "Compulsory First Year Physical Education (Every Wednesday)", 15, [
        ("1.1", "Mandatory 75% Attendance on Every Wednesday P.T. Period (Track Suit & Sports Shoes required)"),
        ("1.2", "Compulsory P.T. Project Book Completion & Submission"),
        ("1.3", "Compulsory P.T. Practical Examination (Term 2)"),
    ]),
]

for sid, unum, utitle, hrs, tlist in extra_units_topics:
    uid = f"{sid}-u{unum}"
    units.append({
        "id": uid,
        "subjectId": sid,
        "unitNumber": unum,
        "title": utitle,
        "allocatedHours": hrs,
        "sortOrder": unum,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })
    for tcode, ttext in tlist:
        topics.append({
            "id": f"{sid}-t-{tcode.replace('.', '-')}",
            "unitId": uid,
            "subjectId": sid,
            "topicCode": tcode,
            "verbatimText": ttext,
            "status": "not_started",
            "confidence": 1,
            "lastRevisedAt": None,
            "updatedAt": NOW,
            "deviceId": DEV,
            "deletedAt": None,
        })

# 35 Exact Lab Workbook Assignments across all 4 workbooks with 2-Minute Signing Viva Q&As
def make_labs(subject_id, wb_ref, items):
    res = []
    half = len(items) // 2
    for idx, (title, viva) in enumerate(items, 1):
        res.append({
            "id": f"{subject_id}-lab-{idx:02d}",
            "subjectId": subject_id,
            "assignmentNo": idx,
            "title": title,
            "workbookRef": wb_ref,
            "marksScored": None,
            "maxMarks": 5,
            "signedStatus": "pending",
            "halfGroup": "first_half" if idx <= half else "second_half",
            "vivaQa": [{"q": q, "a": a} for q, a in viva],
            "codeOrNotes": "",
            "updatedAt": NOW,
            "deviceId": DEV,
            "deletedAt": None,
        })
    return res

lab_assignments = []
lab_assignments.extend(make_labs("sub-c", "CA-112-PR Official LabBook", [
    ("Use of data types, simple operators (expressions)", [
        ("What is the size of int, float, double, and char in C?", "Typically char=1B, int=4B, float=4B, double=8B (verify with sizeof)."),
        ("Difference between / and % operators?", "/ gives quotient (integer division truncates); % gives remainder for integers only."),
        ("Why do we pass &x to scanf()?", "scanf needs the memory address of x to store input directly into it."),
    ]),
    ("Use of decision-making statements (if and if-else, nested structures)", [
        ("Difference between = and ==?", "= assigns a value; == compares two values for equality."),
        ("Condition for a leap year?", "(y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)."),
        ("What is the dangling-else rule?", "An else always matches the nearest unmatched if."),
    ]),
    ("Use of decision-making statements (switch case)", [
        ("What happens if break is omitted in a switch case?", "Execution falls through into the next case until a break or end of switch."),
        ("Which data types are valid in switch()?", "Only integral types: int and char (never float or string)."),
        ("Is default mandatory in switch?", "No, it is optional and runs when no case matches."),
    ]),
    ("Use of simple loops", [
        ("Key difference between while and do-while?", "while is entry-controlled (0+ runs); do-while is exit-controlled (runs at least once)."),
        ("How does EOF work when counting characters?", "getchar() returns EOF (-1) when input stream ends (Ctrl+Z on Windows, Ctrl+D on Linux)."),
        ("What is the difference between break and continue?", "break exits the loop immediately; continue skips the rest of the current iteration."),
    ]),
    ("Use of nested loops", [
        ("In pattern printing, what do outer and inner loops control?", "Outer loop controls rows; inner loop controls columns/characters printed per row."),
        ("What is an Armstrong number?", "A number equal to the sum of its digits each raised to the power of the digit count (e.g., 153 = 1^3+5^3+3^3)."),
        ("What is a perfect number?", "A positive integer equal to the sum of its proper positive divisors (e.g., 6 = 1+2+3, 28)."),
    ]),
    ("Use of standard library functions and menu driven programs", [
        ("Which header files provide isalpha() and sqrt()?", "ctype.h provides character checks (isalpha, isdigit, toupper); math.h provides sqrt, pow, sin."),
        ("Why combine do-while with switch for menu-driven programs?", "do-while displays the menu at least once and repeats until the user selects Exit."),
        ("Why might -lm be needed in gcc on Linux?", "Links the separate math library when using math.h functions."),
    ]),
    ("Use of user defined functions", [
        ("Difference between actual and formal parameters?", "Actual parameters are passed in the function call; formal parameters receive them in the definition."),
        ("What is call by value?", "A copy of the argument is passed; modifying the formal parameter does not alter the original variable."),
        ("Why write a function prototype before main()?", "Tells the compiler the function's return type and parameter types before it is called."),
    ]),
    ("Use of recursive functions", [
        ("What two parts must every recursive function have?", "A base (terminating) condition and a recursive step moving toward the base case."),
        ("What happens if the base condition is missing?", "Infinite recursion exhausts the call stack, causing a stack overflow crash."),
        ("How many moves does Towers of Hanoi take for n disks?", "2^n - 1 moves."),
    ]),
    ("Use of arrays (1-d Arrays) and functions", [
        ("What is the valid index range of int a[n]?", "0 to n-1; accessing a[n] is undefined out-of-bounds memory access."),
        ("How is a 1D array passed to a function in C?", "Its base address decays to a pointer, so changes inside the function modify the original array."),
        ("Prerequisite for Binary Search vs Linear Search?", "Binary Search requires a sorted array (O(log n)); Linear Search works on any array (O(n))."),
    ]),
    ("Use of multidimensional array (2-d Arrays) and functions", [
        ("How does C store 2D arrays in memory?", "In Row-Major order (row 0 elements consecutively, then row 1, etc.)."),
        ("Condition for multiplying Matrix A (m x n) and Matrix B (p x q)?", "Columns of A must equal rows of B (n == p); result size is m x q."),
        ("Why must column size be specified when passing a 2D array to a function?", "The compiler needs the column width to calculate the memory offset: base + (i*cols + j)*sizeof(type)."),
    ]),
]))

lab_assignments.extend(make_labs("sub-web", "SEC-101-CA Official LabBook", [
    ("Creating Simple HTML Pages", [
        ("What is the purpose of <!DOCTYPE html>?", "Declares HTML5 document mode so browsers render in standards mode."),
        ("Difference between <sub> and <sup>?", "<sub> renders subscript (H2O); <sup> renders superscript (X^2)."),
        ("What does the alt attribute on <img> do?", "Displays fallback text if the image fails to load and aids screen-reader accessibility."),
    ]),
    ("HTML programming using lists, tables and hyperlinks", [
        ("Difference between rowspan and colspan?", "rowspan merges cells vertically across rows; colspan merges cells horizontally across columns."),
        ("Difference between <ul> and <ol>?", "<ul> creates an unordered bulleted list; <ol> creates an ordered numbered/lettered list."),
        ("How do you open a hyperlink in a new tab?", "Add target=\"_blank\" to the <a> tag."),
    ]),
    ("HTML programming using frames, iframes", [
        ("Difference between <frameset> and <iframe>?", "<frameset> replaces <body> to split the whole window (deprecated in HTML5); <iframe> embeds a page inside <body>."),
        ("Can <body> and <frameset> be used together?", "No — <frameset> replaces <body> in legacy HTML4 frameset documents."),
    ]),
    ("Creation of forms, case studies by using HTML", [
        ("Difference between GET and POST form methods?", "GET appends form data to the URL (visible, length-limited); POST sends data in the HTTP request body (secure/larger)."),
        ("How do radio buttons enforce single selection?", "All radio inputs in a group must share the exact same name attribute."),
        ("Name 4 HTML5 input types.", "email, number, date, range, color, url, time."),
    ]),
    ("Styling HTML pages using CSS", [
        ("Priority order of Inline, Internal, and External CSS?", "Inline overrides Internal/External; between Internal and External, whichever loads last wins (assuming equal specificity)."),
        ("Difference between #id and .class selectors?", "#id targets one unique element (higher specificity); .class is reusable across many elements."),
        ("What are the 4 layers of the CSS Box Model?", "Content -> Padding -> Border -> Margin."),
    ]),
    ("Bootstrap", [
        ("How many columns are in the Bootstrap Grid System?", "12 equal columns per .row inside a .container or .container-fluid."),
        ("What does col-md-4 mean?", "Spans 4 of 12 columns (one-third width) on medium screens and larger."),
        ("Difference between CDN and local Bootstrap?", "CDN loads fast from internet cache; local files work completely offline."),
    ]),
    ("JavaScript", [
        ("Difference between == and === in JavaScript?", "== compares values with type coercion; === checks strict value AND data type equality."),
        ("What are the 3 JavaScript dialog boxes?", "alert() (message), confirm() (OK/Cancel boolean), prompt() (user text input)."),
        ("How do you read an input box value via DOM?", "document.getElementById('id').value."),
    ]),
    ("Jquery", [
        ("What does $(document).ready() do?", "Waits until the HTML DOM is fully loaded before executing jQuery code."),
        ("Basic jQuery syntax?", "$(selector).action() — e.g., $('#btn').click(function(){ $('p').hide(); })."),
        ("Difference between .text() and .html()?", ".text() sets/gets plain text safely; .html() parses and inserts HTML markup."),
    ]),
]))

lab_assignments.extend(make_labs("sub-elec", "ELC-114-PR Official Workbook", [
    ("Study & Verify the Truth Tables of Logic Gates. Knowing the various IC numbers and internal structure.", [
        ("List the 74-series IC numbers for basic & universal gates.", "7400=NAND, 7402=NOR, 7404=NOT, 7408=AND, 7432=OR, 7486=XOR."),
        ("Which pins are Vcc and GND on standard 14-pin 74xx ICs?", "Pin 14 = Vcc (+5V), Pin 7 = GND."),
        ("Why are NAND and NOR called universal gates?", "Any Boolean function or other gate (AND, OR, NOT, XOR) can be constructed using only NAND or only NOR gates."),
    ]),
    ("Study of Binary to Gray and Gray to Binary Code Converters using K-Map", [
        ("Why is Gray code called a unit-distance code?", "Only 1 bit changes between any two consecutive numbers, reducing switching glitches."),
        ("Formula for Binary to Gray conversion?", "G3 = B3; G2 = B3 XOR B2; G1 = B2 XOR B1; G0 = B1 XOR B0."),
        ("Which gate IC is used to build Binary-Gray converters?", "IC 7486 (Quad 2-input XOR gate)."),
    ]),
    ("Study of Half Adder and Full Adder", [
        ("Boolean expressions for Half Adder Sum and Carry?", "Sum = A XOR B; Carry = A · B."),
        ("Why do we need a Full Adder?", "Half Adder cannot accept a Carry-in (Cin) from a previous bit stage; Full Adder adds A + B + Cin."),
        ("How many Half Adders + OR gates build one Full Adder?", "2 Half Adders + 1 OR gate."),
    ]),
    ("Study of nibble adder /subtractor.", [
        ("Which IC is a 4-bit binary parallel adder?", "IC 7483 (16-pin DIP; Vcc=Pin 5, GND=Pin 12)."),
        ("How do XOR gates switch IC 7483 between Add and Subtract?", "When Mode M=0, B XOR 0 = B (adds A+B); when M=1, B XOR 1 = B' and Cin=1, giving A + 2's complement of B (subtraction)."),
    ]),
    ("Use of Ex-OR gate as a 4-bit parity checker and generator circuits.", [
        ("Difference between even parity and odd parity?", "Even parity makes total number of 1s (data + parity bit) even; odd parity makes total 1s odd."),
        ("Can a single parity bit correct an error?", "No — it can only detect an odd number of single-bit errors, not locate/correct them."),
    ]),
    ("Study of Multiplexer (4:1) and De-multiplexers (1:4)", [
        ("How many select lines does a 4:1 MUX need?", "2 select lines (since 2^2 = 4 inputs)."),
        ("Difference between MUX and DEMUX?", "MUX is many-to-one (data selector); DEMUX is one-to-many (data distributor)."),
    ]),
    ("Study of BCD to Seven Segment Display using IC 74138 and 7447.", [
        ("What is the role of IC 7447?", "BCD-to-7-segment decoder/driver with active-low outputs for a Common Anode display."),
        ("What is IC 74138?", "3-to-8 line decoder/demultiplexer with active-low outputs."),
        ("Difference between Common Anode and Common Cathode 7-segment display?", "Common Anode connects all LED anodes to +5V (active-low turns segments ON); Common Cathode connects cathodes to GND (active-high)."),
    ]),
    ("Study of Decimal/BCD or Binary Encoder", [
        ("Difference between an Encoder and a Decoder?", "Encoder converts 2^n active input lines into an n-bit binary code; Decoder reverses n inputs into 2^n output lines."),
        ("How many outputs does a Decimal-to-BCD encoder have?", "4 output lines (D, C, B, A representing 8-4-2-1 BCD)."),
    ]),
]))

lab_assignments.extend(make_labs("sub-math", "MTC-112-PR Official Workbook", [
    ("Special types of graphs, basic terminologies, properties.", [
        ("State the Handshaking Lemma.", "Sum of degrees of all vertices equals twice the number of edges: sum deg(v) = 2|E|."),
        ("How many edges does a complete graph K_n have?", "n(n - 1) / 2 edges."),
        ("Difference between simple graph, multigraph, and pseudograph?", "Simple: no parallel edges or loops; Multigraph: allows parallel edges; Pseudograph: allows both parallel edges and self-loops."),
    ]),
    ("Matrix representation and elementary results.", [
        ("How do you tell if a graph is bipartite?", "Its vertices can be partitioned into 2 disjoint sets with edges only between sets (equivalently, it has no odd-length cycle)."),
        ("Difference between Adjacency Matrix and Incidence Matrix?", "Adjacency Matrix is |V| x |V| (vertex-to-vertex); Incidence Matrix is |V| x |E| (vertex-to-edge)."),
    ]),
    ("Isomorphism of graphs, Walk, trail, path, Cut edge, Cut vertex.", [
        ("Necessary invariants to check before testing isomorphism?", "Same number of vertices, same number of edges, and identical degree sequences."),
        ("Exact difference between Walk, Trail, and Path?", "Walk: repeats vertices/edges; Trail: no repeated edges; Path: no repeated vertices (or edges)."),
        ("What is a Bridge (Cut edge)?", "An edge whose removal increases the number of connected components."),
    ]),
    ("Terminologies and properties of tree, Binary tree.", [
        ("How many edges does a tree with n vertices always have?", "Exactly n - 1 edges (connected and acyclic)."),
        ("Define eccentricity, radius, diameter, and center of a tree.", "Eccentricity = max distance from v; Radius = min eccentricity; Diameter = max eccentricity; Center = vertex/vertices with min eccentricity."),
    ]),
    ("Kruskal's algorithm to find minimal spanning tree.", [
        ("Core greedy rule of Kruskal's algorithm?", "Sort all edges in non-decreasing weight order and add the cheapest edge that does NOT form a cycle, until n-1 edges are chosen."),
        ("Does Kruskal's work on disconnected graphs?", "It produces a Minimum Spanning Forest (one MST per component)."),
    ]),
    ("Prim's algorithm to find minimal spanning tree", [
        ("How does Prim's differ from Kruskal's?", "Prim's grows a single connected tree from a chosen start vertex by repeatedly adding the minimum-weight edge crossing the cut to an unvisited vertex."),
        ("Will Prim's and Kruskal's always produce the same total MST weight?", "Yes, always the exact same minimum total weight (even if tie edges produce different valid MST shapes)."),
    ]),
    ("Shortest path problem by Dijkstra's algorithm.", [
        ("What edge-weight constraint does Dijkstra's algorithm require?", "All edge weights must be non-negative (>= 0)."),
        ("What does Dijkstra's compute?", "Shortest path distance from a single source vertex to a target (or all other vertices)."),
    ]),
    ("BFS.", [
        ("Which data structure drives Breadth-First Search (BFS)?", "A Queue (FIFO — explores level by level)."),
        ("Key property of a BFS tree on an unweighted graph?", "Finds the shortest path (fewest edges) from the starting vertex to every reachable vertex."),
    ]),
    ("DFS.", [
        ("Which data structure drives Depth-First Search (DFS)?", "A Stack (LIFO) or Recursion — explores as deep as possible before backtracking."),
        ("Name two applications of DFS.", "Cycle detection, topological sorting, finding connected components / bridges."),
    ]),
]))

# Pre-seeded Garware 25 CA (10 Test + 15 Other) + 25 SEE assessments (reflecting user's actual 6/10 Test 1 on C, Web, Elec, Math)
assessments = []
def add_theory_assessments(sid, test1_score=None, test1_locked=False):
    assessments.extend([
        {"id": f"{sid}-ca-test1", "subjectId": sid, "componentType": "CA_TEST_10", "title": "Internal Written Test (10M)", "scoredMarks": test1_score, "maxMarks": 10, "isLocked": test1_locked, "examDate": "2026-09-04", "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
        {"id": f"{sid}-ca-other", "subjectId": sid, "componentType": "CA_OTHER_15", "title": "Continuous Assessment (Assignments/Tests - 15M)", "scoredMarks": 14, "maxMarks": 15, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
        {"id": f"{sid}-see", "subjectId": sid, "componentType": "SEE_25", "title": "Semester End Exam (SEE - 25M)", "scoredMarks": 22, "maxMarks": 25, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
    ])

def add_practical_assessments(sid):
    assessments.extend([
        {"id": f"{sid}-lab-wb", "subjectId": sid, "componentType": "LAB_WORKBOOK_10", "title": "Lab Workbook Submissions (10M)", "scoredMarks": 7, "maxMarks": 10, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
        {"id": f"{sid}-lab-int", "subjectId": sid, "componentType": "LAB_INTERNAL_15", "title": "Internal Practical Test / Viva (15M)", "scoredMarks": 13, "maxMarks": 15, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
        {"id": f"{sid}-lab-ext", "subjectId": sid, "componentType": "LAB_EXTERNAL_25", "title": "External Practical Exam (25M)", "scoredMarks": 23, "maxMarks": 25, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
    ])

add_theory_assessments("sub-c", 6, True)
add_practical_assessments("sub-c")
add_theory_assessments("sub-web", 6, True)
add_theory_assessments("sub-elec", 6, True)
add_practical_assessments("sub-elec")
add_theory_assessments("sub-math", 6, True)
add_practical_assessments("sub-math")
add_theory_assessments("sub-eng", 8, False)
add_theory_assessments("sub-evs", 9, False)
add_theory_assessments("sub-iks", 9, False)
assessments.extend([
    {"id": "sub-pt-proj", "subjectId": "sub-pt", "componentType": "PT_PROJECT", "title": "Compulsory P.T. Project Book", "scoredMarks": None, "maxMarks": 25, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
    {"id": "sub-pt-exam", "subjectId": "sub-pt", "componentType": "PT_EXAM", "title": "Term 2 P.T. Practical Exam", "scoredMarks": None, "maxMarks": 25, "isLocked": False, "examDate": None, "updatedAt": NOW, "deviceId": DEV, "deletedAt": None},
])

# Pre-load COMPLETE 8-Subject Study Notes (C, Web, Digital Electronics, Graph Theory, English, EVS 302 slides, IKS, Wed P.T.)
notes = []

for n in NOTES_C_WEB + NOTES_ELEC_MATH_IKS:
    notes.append({
        "id": n["id"],
        "subjectId": n["subjectId"],
        "unitId": n["unitId"],
        "topicId": None,
        "title": n["title"],
        "markdownBody": n["markdownBody"],
        "sourceType": n["sourceType"],
        "isPinned": n["isPinned"],
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })

evs_files = [
    ("evs-m1", "sub-evs-u1", "EVS Module 1: Introduction to Environmental Studies", "01_Module_1_Intro_to_EVS_Verbatim.md", "official_slide"),
    ("evs-m2p1", "sub-evs-u2", "EVS Module 2 (Part 1): Terrestrial Ecosystems — Forest, Grassland & Desert", "02_Module_2_Ecosystems_Verbatim.md", "official_slide"),
    ("evs-m2p2", "sub-evs-u2", "EVS Module 2 (Part 2): Aquatic Ecosystems — Rivers, Wetlands, Mangroves & Reefs", "02b_Module_2_Part2_Aquatic_Ecosystems_Generated.md", "generated_companion"),
    ("evs-m3", "sub-evs-u3", "EVS Module 3: Natural Resources — Land, Deforestation, Water & Energy", "05_Module_3_Natural_Resources_Generated.md", "generated_companion"),
    ("evs-m4p1", "sub-evs-u4", "EVS Module 4 (Part 1): Biological Diversity, Zones & Hotspots", "03_Module_4_Part1_Biological_Diversity_Verbatim.md", "official_slide"),
    ("evs-m4p2", "sub-evs-u4", "EVS Module 4 (Part 2): India as a Mega-Biodiversity Nation", "04_Module_4_Part2_Mega_Biodiversity_India_Verbatim.md", "official_slide"),
    ("evs-m4p3", "sub-evs-u4", "EVS Module 4 (Part 3): Threats, Conservation & Biodiversity Values", "06_Module_4_Part3_Threats_Conservation_and_Services_Generated.md", "generated_companion"),
]
for nid, uid, title, fname, stype in evs_files:
    fpath = os.path.join(EVS_DIR, fname)
    raw_body = read_text(fpath) if os.path.exists(fpath) else ""
    body = transform_evs_note(f"note-{nid}", raw_body, title)
    notes.append({
        "id": f"note-{nid}",
        "subjectId": "sub-evs",
        "unitId": uid,
        "topicId": None,
        "title": title,
        "markdownBody": body,
        "sourceType": stype,
        "isPinned": nid in ("evs-m3", "evs-m4p3"),
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })

eng_grammar_body = read_text(os.path.join(SYL_DIR, "10_AEC-101-ENG_English_Official_Syllabus_Verbatim.md"))
notes.append({
    "id": "note-eng-grammar",
    "subjectId": "sub-eng",
    "unitId": "sub-eng-u3",
    "topicId": None,
    "title": "English Grammar Master Guide (Verbs, Modals, Concord, 12 Tenses, Punctuation & Drills)",
    "markdownBody": eng_grammar_body,
    "sourceType": "official_slide",
    "isPinned": True,
    "updatedAt": NOW,
    "deviceId": DEV,
    "deletedAt": None,
})

notes.append({
    "id": "note-pt-rules",
    "subjectId": "sub-pt",
    "unitId": "sub-pt-u1",
    "topicId": None,
    "title": "Physical Education (Every Wednesday) — Mandatory Rules & Checklist",
    "markdownBody": (
        "# Compulsory First Year Physical Education (P.E. / Wednesday P.T.)\n\n"
        "- **Schedule:** Every **Wednesday**\n"
        "- **Semester I Attendance Base:** **15 total P.E. sessions** in Semester I.\n"
        "- **Mandatory Qualifying Baseline:** Minimum **10 sessions present** out of 15 (maximum 5 absences allowed).\n"
        "- **Required Uniform:** **Track Suit and Sports Shoes** (mandatory for P.T. period and examination).\n"
        "- **P.T. Project Book:** Compulsory submission; counts directly toward P.T. examination marks.\n"
        "- **P.T. Practical Exam:** Conducted in Term 2 (compulsory even for NSS/NCC exempted parade students).\n"
    ),
    "sourceType": "exam_cheat_sheet",
    "isPinned": True,
    "updatedAt": NOW,
    "deviceId": DEV,
    "deletedAt": None,
})

# Official Div A Timetable (Sept 21 Lecture + Oct 19 Practical + Wednesday PT)
timetable_slots = [
    # Lectures (Mon–Fri, CS 07)
    ("tt-mon-1", "sub-eng", "Mon", "10:00", "11:00", "lecture", "ALL", "CS 07"),
    ("tt-mon-2", "sub-c", "Mon", "11:00", "12:00", "lecture", "ALL", "CS 07"),
    ("tt-tue-1", "sub-eng", "Tue", "10:00", "11:00", "lecture", "ALL", "CS 07"),
    ("tt-tue-2", "sub-web", "Tue", "11:00", "12:00", "lecture", "ALL", "CS 07"),
    ("tt-wed-1", "sub-elec", "Wed", "10:00", "11:00", "lecture", "ALL", "CS 07"),
    ("tt-wed-2", "sub-c", "Wed", "11:00", "12:00", "lecture", "ALL", "CS 07"),
    ("tt-wed-pt", "sub-pt", "Wed", "08:00", "09:00", "pt", "ALL", "College Ground (Track Suit & Sports Shoes)"),
    ("tt-thu-1", "sub-math", "Thu", "10:00", "11:00", "lecture", "ALL", "CS 07"),
    ("tt-thu-2", "sub-web", "Thu", "11:00", "12:00", "lecture", "ALL", "CS 07"),
    ("tt-fri-1", "sub-math", "Fri", "10:00", "11:00", "lecture", "ALL", "CS 07"),
    ("tt-fri-2", "sub-elec", "Fri", "11:00", "12:00", "lecture", "ALL", "CS 07"),
    # Practicals (Oct 19 Afternoon schedule for all 6 batches — filterable by user's selected batch)
    ("tt-p-c-b1", "sub-c", "Mon", "12:30", "15:30", "practical", "B1", "BCA Circular Building"),
    ("tt-p-c-b2", "sub-c", "Tue", "12:30", "15:30", "practical", "B2", "BCA Circular Building"),
    ("tt-p-c-b3", "sub-c", "Wed", "12:30", "15:30", "practical", "B3", "BCA Circular Building"),
    ("tt-p-c-b4", "sub-c", "Thu", "12:30", "15:30", "practical", "B4", "BCA Circular Building"),
    ("tt-p-c-b5", "sub-c", "Fri", "12:30", "15:30", "practical", "B5", "BCA Circular Building"),
    ("tt-p-c-b6", "sub-c", "Sat", "12:30", "15:30", "practical", "B6", "BCA Circular Building"),
    ("tt-p-w-b2", "sub-web", "Mon", "12:30", "15:30", "practical", "B2", "BCA Circular Building"),
    ("tt-p-w-b3", "sub-web", "Tue", "12:30", "15:30", "practical", "B3", "BCA Circular Building"),
    ("tt-p-w-b4", "sub-web", "Wed", "12:30", "15:30", "practical", "B4", "BCA Circular Building"),
    ("tt-p-w-b5", "sub-web", "Thu", "12:30", "15:30", "practical", "B5", "BCA Circular Building"),
    ("tt-p-w-b6", "sub-web", "Fri", "12:30", "15:30", "practical", "B6", "BCA Circular Building"),
    ("tt-p-w-b1", "sub-web", "Sat", "12:30", "15:30", "practical", "B1", "BCA Circular Building"),
    ("tt-p-e-b3", "sub-elec", "Mon", "12:30", "15:30", "practical", "B3", "Electronics Lab, New Ed. Bldg"),
    ("tt-p-e-b4", "sub-elec", "Tue", "12:30", "15:30", "practical", "B4", "Electronics Lab, New Ed. Bldg"),
    ("tt-p-e-b5", "sub-elec", "Wed", "12:30", "15:30", "practical", "B5", "Electronics Lab, New Ed. Bldg"),
    ("tt-p-e-b6", "sub-elec", "Thu", "12:30", "15:30", "practical", "B6", "Electronics Lab, New Ed. Bldg"),
    ("tt-p-e-b1", "sub-elec", "Fri", "12:30", "15:30", "practical", "B1", "Electronics Lab, New Ed. Bldg"),
    ("tt-p-e-b2", "sub-elec", "Sat", "12:30", "15:30", "practical", "B2", "Electronics Lab, New Ed. Bldg"),
    ("tt-p-m-mon", "sub-math", "Mon", "12:30", "15:30", "practical", "B4", "CS 07 Circular Building"),
    ("tt-p-m-tue", "sub-math", "Tue", "12:30", "15:30", "practical", "B5", "CS 07 Circular Building"),
    ("tt-p-m-wed", "sub-math", "Wed", "12:30", "15:30", "practical", "B1", "CS 07 Circular Building"),
    ("tt-p-m-thu", "sub-math", "Thu", "12:30", "15:30", "practical", "B2", "CS 07 Circular Building"),
    ("tt-p-m-fri", "sub-math", "Fri", "12:30", "15:30", "practical", "B3", "CS 07 Circular Building"),
]

timetable_objs = [
    {
        "id": tid,
        "semesterId": SEM_ID,
        "subjectId": sid,
        "dayOfWeek": day,
        "startTime": st,
        "endTime": en,
        "slotType": stype,
        "batch": batch,
        "venue": venue,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    }
    for tid, sid, day, st, en, stype, batch, venue in timetable_slots
]

portal_trackers = [
    {
        "id": "portal-iks-bori",
        "subjectId": "sub-iks",
        "platformName": "Bharatvidya-BORI",
        "courseTitle": "Introduction to Bharatiya Knowledge Systems (IKS)",
        "totalLessons": 114,
        "completedLessons": 0,
        "examCompleted": False,
        "certificateEarned": False,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    }
]

# 50 Semester I 4-Option Question Mock Tests (35 Unit/Topic Mocks + 5 Full Subject Papers + 10 Full-Syllabus 100-Mark Grand Mocks)
all_unit_banks_raw = BANKS_C_WEB + BANKS_ELEC_MATH + BANKS_EVS_ENG_IKS_PT
all_mcqs_raw = MCQS_C_WEB + MCQS_ELEC_MATH + MCQS_EVS_ENG_IKS_PT

mcq_questions = []
qids_by_bank = {}
qids_by_subject = {}
seen_stems = set()

for idx, (bid, sid, uid, qtxt, code, oa, ob, oc, od, ans, exp, diff) in enumerate(all_mcqs_raw, 1):
    stem_norm = re.sub(r"\s+", " ", qtxt.strip().lower())
    if stem_norm in seen_stems:
        raise ValueError(f"Duplicate MCQ stem detected at #{idx}: {qtxt[:80]}")
    seen_stems.add(stem_norm)
    opts = [oa.strip(), ob.strip(), oc.strip(), od.strip()]
    if any(not o for o in opts) or len(set(opts)) != 4:
        raise ValueError(f"Invalid or duplicate options at #{idx}: {qtxt[:80]}")
    if ans not in ("A", "B", "C", "D"):
        raise ValueError(f"Invalid correct option {ans} at #{idx}")
    if re.search(r"\bCET\b", f"{qtxt} {exp}"):
        raise ValueError(f"Forbidden CET label found in question #{idx}: {qtxt[:80]}")

    qid = f"mcq-s1-{idx:04d}"
    mcq_questions.append({
        "id": qid,
        "bankId": bid,
        "subjectId": sid,
        "unitId": uid,
        "topicId": None,
        "questionText": qtxt,
        "codeSnippet": code,
        "optionA": oa,
        "optionB": ob,
        "optionC": oc,
        "optionD": od,
        "correctOption": ans,
        "explanation": exp,
        "difficulty": diff,
        "timesSeen": 0,
        "timesCorrect": 0,
        "nextReviewAt": None,
        "isBookmarked": False,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })
    qids_by_bank.setdefault(bid, []).append(qid)
    qids_by_subject.setdefault(sid, []).append(qid)


def pick_stratified(pool, count, offset_idx):
    """Deterministically picks `count` distinct question IDs spread evenly across `pool`."""
    n = len(pool)
    if count >= n:
        return list(pool)
    # Stride cleanly across units so every mock spans all units of that subject
    step = n / count
    picked = []
    used = set()
    shift = (offset_idx * 7) % n
    for i in range(count):
        pos = int((shift + i * step) % n)
        while pool[pos] in used:
            pos = (pos + 1) % n
        used.add(pool[pos])
        picked.append(pool[pos])
    return picked


mcq_banks = []
# Mocks #01..#35: Unit & Topic Mastery Mocks (dedicated 25-30 Qs each)
for b in all_unit_banks_raw:
    qlist = qids_by_bank.get(b["id"], [])
    mpq = b.get("marksPerQuestion", 2)
    mcq_banks.append({
        "id": b["id"],
        "semesterId": SEM_ID,
        "subjectId": b["subjectId"],
        "mockNumber": b["mockNumber"],
        "category": b.get("category", "unit_test"),
        "questionIds": qlist,
        "title": b["title"],
        "description": b["description"],
        "examMode": "subject_mock",
        "totalMarks": len(qlist) * mpq,
        "marksPerQuestion": mpq,
        "negativeMarking": 0,
        "durationMinutes": b.get("durationMinutes", 30),
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })

# Mocks #36..#40: 5 Full Subject Paper Mocks (40 Qs, 80 Marks, 60 min each)
subject_full_specs = [
    ("bank-m36-full-c", 36, "sub-c", "Mock #36 — C Programming Full Subject Paper", "40 comprehensive 4-option questions spanning all 4 C Programming units, code outputs, storage classes, recursion & sorting.", [("sub-c", 40)]),
    ("bank-m37-full-web", 37, "sub-web", "Mock #37 — Web Designing Full Subject Paper", "40 comprehensive 4-option questions across HTML5, Forms, CSS3, Box Model, Bootstrap, JavaScript DOM & jQuery.", [("sub-web", 40)]),
    ("bank-m38-full-elec", 38, "sub-elec", "Mock #38 — Digital Electronics Full Subject Paper", "40 comprehensive 4-option questions covering Number Systems, 1's/2's Complement, Gates, K-Maps, IC 7483 Adders & MUX/Decoders.", [("sub-elec", 40)]),
    ("bank-m39-full-math", 39, "sub-math", "Mock #39 — Graph Theory Full Subject Paper", "40 comprehensive 4-option questions covering Handshaking Lemma, Matrices, Trees, Kruskal/Prim/Dijkstra, BFS/DFS & Neo4j.", [("sub-math", 40)]),
    ("bank-m40-full-foundation", 40, None, "Mock #40 — EVS, English, IKS & P.T. Combined Full Paper", "40 curated 4-option questions covering all 4 EVS modules (302 slides), English Literature & Grammar, IKS & Wednesday P.T.", [("sub-evs", 16), ("sub-eng", 12), ("sub-iks", 9), ("sub-pt", 3)]),
]
for idx_s, (bid, mnum, sid, title, desc, quota) in enumerate(subject_full_specs):
    qlist = []
    for q_sid, q_cnt in quota:
        qlist.extend(pick_stratified(qids_by_subject[q_sid], q_cnt, idx_s + 1))
    mcq_banks.append({
        "id": bid,
        "semesterId": SEM_ID,
        "subjectId": sid,
        "mockNumber": mnum,
        "category": "subject_mock",
        "questionIds": qlist,
        "title": title,
        "description": desc,
        "examMode": "subject_mock",
        "totalMarks": len(qlist) * 2,
        "marksPerQuestion": 2,
        "negativeMarking": 0,
        "durationMinutes": 60,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })

# Mocks #41..#50: 10 Full-Syllabus Semester I 100-Mark Grand Mock Tests (50 Qs each = 100 Marks, 90 min)
grand_themes = [
    ("Foundations & Core Concepts", "Balanced 100-mark paper covering all 8 Semester I subjects with foundational theory & code questions."),
    ("Applied Programming & Logic", "100-mark mixed paper emphasizing C dry-runs, Web forms/CSS, Boolean logic & Graph properties."),
    ("Mid-Term Mastery Paper A", "Full-syllabus 50-question paper testing Units 1–2 depth alongside EVS ecosystems & English prose."),
    ("Mid-Term Mastery Paper B", "Full-syllabus 50-question paper balancing K-Maps, recursion, JS DOM, trees & natural resources."),
    ("Pre-Practical Viva & Circuits", "100-mark paper blending lab-heavy C arrays, IC 7483/MUX circuits, MST algorithms & biodiversity."),
    ("High-Yield Exam Drill A", "50 high-yield 4-option questions curated across all 8 Garware Semester I courses."),
    ("High-Yield Exam Drill B", "50 distinct 4-option questions spanning storage classes, jQuery, Gray codes, Dijkstra & English grammar."),
    ("Speed & Accuracy Challenge", "Timed 90-minute 100-mark simulator covering every major Semester I syllabus unit."),
    ("Final Revision Grand Paper A", "Comprehensive pre-exam 100-mark test spanning all 26 units, 302 EVS slides, IKS & Wednesday P.T."),
    ("Final Revision Grand Paper B", "Capstone 100-mark Semester I full-syllabus 4-option mock test across all 8 subjects."),
]
grand_quota = [
    ("sub-c", 12),
    ("sub-web", 8),
    ("sub-elec", 8),
    ("sub-math", 8),
    ("sub-evs", 7),
    ("sub-eng", 4),
    ("sub-iks", 2),
    ("sub-pt", 1),
]
for g_idx, (g_subtitle, g_desc) in enumerate(grand_themes):
    mnum = 41 + g_idx
    qlist = []
    for q_sid, q_cnt in grand_quota:
        pool = qids_by_subject[q_sid]
        start = (g_idx * q_cnt) % len(pool)
        chosen = []
        used_local = set()
        for j in range(q_cnt):
            pos = (start + j) % len(pool)
            while pool[pos] in used_local:
                pos = (pos + 1) % len(pool)
            used_local.add(pool[pos])
            chosen.append(pool[pos])
        qlist.extend(chosen)
    mcq_banks.append({
        "id": f"bank-m{mnum:02d}-grand-{g_idx + 1:02d}",
        "semesterId": SEM_ID,
        "subjectId": None,
        "mockNumber": mnum,
        "category": "grand_mock",
        "questionIds": qlist,
        "title": f"Mock #{mnum} — Sem I Grand Mock #{g_idx + 1}: {g_subtitle}",
        "description": g_desc,
        "examMode": "cet_100",
        "totalMarks": len(qlist) * 2,
        "marksPerQuestion": 2,
        "negativeMarking": 0,
        "durationMinutes": 90,
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })

# Append the 6 new C Programming & Graph Theory deep-dive structural notes (28 -> 34 notes)
for dn in NOTES_C_MATH_DEEP:
    notes.append({
        "id": dn["id"],
        "subjectId": dn["subjectId"],
        "unitId": dn.get("unitId"),
        "topicId": None,
        "title": dn["title"],
        "markdownBody": dn["markdownBody"],
        "sourceType": dn.get("sourceType", "exam_cheat_sheet"),
        "isPinned": dn.get("isPinned", False),
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    })

# Inject v1.3.0 visuals & structural blueprints across all 34 notes, 35 labs, and visual MCQs
enhance_notes_with_visuals(notes)
attach_lab_visuals(lab_assignments)
attach_mcq_visuals(mcq_questions)

# Seed 5 completed Semester I Wednesday P.E. sessions (Base 15 / Min 10 baseline)
initial_pt_dates = ["2026-09-16", "2026-09-23", "2026-09-30", "2026-10-07", "2026-10-14"]
initial_attendance_logs = [
    {
        "id": f"pt-sem1-seed-{i}",
        "subjectId": "sub-pt",
        "dateIso": d,
        "slotType": "pt",
        "status": "present",
        "note": f"Semester I P.E. Session #{i} (Seeded baseline progress)",
        "updatedAt": NOW + i,
        "deviceId": DEV,
        "deletedAt": None,
    }
    for i, d in enumerate(initial_pt_dates, 1)
]

# Strict Quality Assertions before saving
assert len(mcq_banks) == 50, f"Expected exactly 50 mock banks, got {len(mcq_banks)}"
assert len(mcq_questions) >= 1000, f"Expected >= 1000 unique questions, got {len(mcq_questions)}"
assert len(notes) == 34, f"Expected 34 study notes (28 core + 6 C/Math deep dives), got {len(notes)}"
for n in notes:
    if n["subjectId"] == "sub-evs":
        assert not re.search(r"^#{1,4}\s*Slide\s+\d+\b", n["markdownBody"], flags=re.MULTILINE | re.IGNORECASE), (
            f"Raw Slide header still present in {n['id']}"
        )
for b in mcq_banks:
    if re.search(r"\bCET\b", f"{b['title']} {b['description']}"):
        raise ValueError(f"Forbidden CET label in bank {b['id']}")
    assert len(b["questionIds"]) >= 25, f"Bank {b['id']} has too few questions: {len(b['questionIds'])}"

note_subjects = {n["subjectId"] for n in notes}
for s in subjects:
    assert s["id"] in note_subjects, f"Missing built-in study notes for subject {s['id']} ({s['shortName']})"

pack = {
    "packVersion": "1.4.0-sem1",
    "degreeTrack": "BCA_SCIENCE_3YR",
    "semester": {
        "id": SEM_ID,
        "yearNumber": 1,
        "semesterNumber": 1,
        "academicYear": "2026-27",
        "title": "FY BCA (Science) — Semester I",
        "isActive": True,
        "packVersion": "1.4.0-sem1",
        "updatedAt": NOW,
        "deviceId": DEV,
        "deletedAt": None,
    },
    "subjects": subjects,
    "units": units,
    "topics": topics,
    "labAssignments": lab_assignments,
    "assessments": assessments,
    "notes": notes,
    "timetableSlots": timetable_objs,
    "initialAttendanceLogs": initial_attendance_logs,
    "portalTrackers": portal_trackers,
    "mcqBanks": mcq_banks,
    "mcqQuestions": mcq_questions,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(pack, f, indent=2, ensure_ascii=False)

print(
    f"[OK] Built {OUT_JSON} ({os.path.getsize(OUT_JSON):,} bytes) | "
    f"subjects={len(subjects)}, units={len(units)}, topics={len(topics)}, "
    f"labs={len(lab_assignments)}, assessments={len(assessments)}, notes={len(notes)}, "
    f"timetable={len(timetable_objs)}, mockBanks={len(mcq_banks)}, uniqueMcqs={len(mcq_questions)}"
)
