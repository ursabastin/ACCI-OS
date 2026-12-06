"""
Builds and verifies the curated 110-topic Semester I Focus Video Catalog
for ACCI OS v1.5.0 (`packages/core/src/seeds/topic_videos.json`).

Usage:
  py -u scripts/build_topic_videos.py            # Curate + verify all 110 topics
  py -u scripts/build_topic_videos.py --verify   # Verify existing JSON against YouTube oEmbed
"""

import concurrent.futures
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEM1_PACK = ROOT / "packages" / "core" / "src" / "seeds" / "sem1_fy.json"
OUT_JSON = ROOT / "packages" / "core" / "src" / "seeds" / "topic_videos.json"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

# Trusted high-clarity university/CS educators boosted in candidate ranking
PREFERRED_CHANNELS = (
    "neso academy",
    "jenny's lectures",
    "gate smashers",
    "all about electronics",
    "abdul bari",
    "bro code",
    "apna college",
    "codewithharry",
    "freecodecamp",
    "knowledge gate",
    "easy engineering",
    "magnet brains",
    "neo4j",
    "khan academy",
    "crashcourse",
    "learn coding",
    "programmingwithmosh",
    "supersimpledev",
    "wscube tech",
    "traversy media",
    "telusko",
    "college wallah",
    "unacademy",
    "study iq",
    "amit sengupta",
    "dr. gajendra purohit",
    "nptel",
    "cec",
    "swayam",
    "english with lucy",
    "bbc learning english",
    "study lovers",
    "english academy",
    "extra class",
)

# Tailored high-precision search queries for every single Semester I academic topic (110 topics)
TOPIC_QUERY_MAP = {
    # ── C PROGRAMMING (28 topics) ─────────────────────────────────────────
    "sub-c-t-1-1": "problem solving using computer steps C programming Neso Academy",
    "sub-c-t-1-2": "types of programming languages low level high level assembly C Jenny's Lectures",
    "sub-c-t-1-3": "algorithm definition characteristics examples C programming Jenny's Lectures",
    "sub-c-t-1-4": "flowchart notations examples comparison with algorithm C programming",
    "sub-c-t-1-5": "structure of C program first C program hello world Neso Academy",
    "sub-c-t-1-6": "compilation process in C compiler vs interpreter Jenny's Lectures",
    "sub-c-t-1-7": "character set keywords identifiers in C programming Jenny's Lectures",
    "sub-c-t-1-8": "variables constants escape sequences enum in C programming Neso Academy",
    "sub-c-t-1-9": "data types in C programming built in user defined Neso Academy",
    "sub-c-t-1-10": "operators and expressions in C programming Neso Academy",
    "sub-c-t-1-11": "arithmetic relational logical bitwise increment decrement operators in C Neso Academy",
    "sub-c-t-1-12": "formatted input output printf scanf format specifiers in C Jenny's Lectures",
    "sub-c-t-2-1": "if if-else else-if ladder switch case in C programming Neso Academy",
    "sub-c-t-2-2": "loops in C while do while for loop Neso Academy",
    "sub-c-t-2-3": "break and continue statement in C programming Neso Academy",
    "sub-c-t-2-4": "nested loops and nested if else in C programming Jenny's Lectures",
    "sub-c-t-2-5": "goto statement unconditional branching in C programming Jenny's Lectures",
    "sub-c-t-3-1": "functions in C programming standard library and user defined Neso Academy",
    "sub-c-t-3-2": "actual and formal parameters arguments in C functions Neso Academy",
    "sub-c-t-3-3": "call by value and return statement in C programming Neso Academy",
    "sub-c-t-3-4": "recursion recursive functions in C programming Neso Academy",
    "sub-c-t-3-5": "scope of variables and storage classes auto static extern register in C Neso Academy",
    "sub-c-t-4-1": "introduction to arrays in C advantages disadvantages Neso Academy",
    "sub-c-t-4-2": "one dimensional and two dimensional arrays in C Neso Academy",
    "sub-c-t-4-3": "array declaration initialization accessing elements in C Jenny's Lectures",
    "sub-c-t-4-4": "memory representation of 2D array row major and column major order Jenny's Lectures",
    "sub-c-t-4-5": "passing array to function in C programming Jenny's Lectures",
    "sub-c-t-4-6": "linear search and bubble sort in C programming Jenny's Lectures",
    # ── WEB DESIGNING (34 topics) ─────────────────────────────────────────
    "sub-web-t-1-1": "introduction to HTML structure of HTML document tutorial",
    "sub-web-t-1-2": "HTML tags attributes and HTML comments tutorial Bro Code",
    "sub-web-t-1-3": "HTML text formatting tags bold italic strong em mark tutorial",
    "sub-web-t-1-4": "HTML headings and paragraphs h1 to h6 p br hr tutorial",
    "sub-web-t-1-5": "HTML CSS colors RGB Hex HSL values explained tutorial",
    "sub-web-t-1-6": "HTML images img tag src alt width height tutorial Bro Code",
    "sub-web-t-1-7": "HTML lists ordered unordered description list ol ul dl tutorial Bro Code",
    "sub-web-t-1-8": "HTML tables tr th td rowspan colspan tutorial Bro Code",
    "sub-web-t-1-9": "HTML hyperlinks anchor tag and image links tutorial Bro Code",
    "sub-web-t-1-10": "HTML iframe tag and frames explained tutorial",
    "sub-web-t-2-1": "HTML form input elements textbox textarea button radio checkbox select tutorial",
    "sub-web-t-2-2": "HTML forms complete tutorial form design Bro Code",
    "sub-web-t-2-3": "HTTP GET vs POST methods in HTML forms explained",
    "sub-web-t-2-4": "HTML5 new form input types date email range color required tutorial",
    "sub-web-t-3-1": "introduction to CSS cascading style sheets beginners tutorial",
    "sub-web-t-3-2": "ways to apply CSS inline internal external CSS tutorial",
    "sub-web-t-3-3": "CSS box model border margin padding positioning background text tutorial",
    "sub-web-t-3-4": "CSS ID and class selectors difference explained tutorial",
    "sub-web-t-3-5": "HTML div and span tags block vs inline elements tutorial",
    "sub-web-t-3-6": "CSS3 gradients transitions animations tutorial beginners",
    "sub-web-t-3-7": "Bootstrap 5 introduction crash course grid system tutorial",
    "sub-web-t-3-8": "Bootstrap tables images buttons components tutorial",
    "sub-web-t-4-1": "client side vs server side scripting concept of script web development",
    "sub-web-t-4-2": "introduction to JavaScript beginners tutorial Bro Code",
    "sub-web-t-4-3": "JavaScript variables operators if else loops control structures tutorial",
    "sub-web-t-4-4": "JavaScript functions parameters return statement tutorial Bro Code",
    "sub-web-t-4-5": "JavaScript event handling onclick addEventListener tutorial",
    "sub-web-t-4-6": "JavaScript Math object and Date object tutorial",
    "sub-web-t-4-7": "JavaScript String object and string methods tutorial Bro Code",
    "sub-web-t-4-8": "JavaScript DOM Document Object Model explained tutorial",
    "sub-web-t-4-9": "JavaScript form validation tutorial email password required",
    "sub-web-t-4-10": "jQuery introduction tutorial for beginners",
    "sub-web-t-4-11": "jQuery selectors CDN include jQuery in HTML tutorial",
    "sub-web-t-4-12": "jQuery DOM manipulation html text val append css tutorial",
    # ── DIGITAL ELECTRONICS (8 topics) ────────────────────────────────────
    "sub-elec-t-1-1": "number systems binary decimal octal hexadecimal conversion Neso Academy",
    "sub-elec-t-1-2": "BCD code Gray code ASCII parity bit digital electronics Neso Academy",
    "sub-elec-t-1-3": "signed unsigned numbers 1s and 2s complement binary arithmetic Neso Academy",
    "sub-elec-t-2-1": "basic logic gates AND OR NOT NAND NOR XOR XNOR Neso Academy",
    "sub-elec-t-2-2": "Boolean algebra laws theorems De Morgan's theorem simplification Neso Academy",
    "sub-elec-t-2-3": "Karnaugh map K-map 2 3 4 variable minimization SOP POS Neso Academy",
    "sub-elec-t-3-1": "half adder full adder 4 bit binary adder subtractor digital electronics Neso Academy",
    "sub-elec-t-3-2": "multiplexer demultiplexer encoder decoder BCD to 7 segment Neso Academy",
    # ── GRAPH THEORY (15 topics) ──────────────────────────────────────────
    "sub-math-t-1-1": "introduction to graph theory definitions degree handshaking lemma Gate Smashers",
    "sub-math-t-1-2": "types of graphs complete bipartite regular planar graph theory Gate Smashers",
    "sub-math-t-1-3": "applications of graph theory bipartite complete graphs computer science",
    "sub-math-t-1-4": "adjacency matrix incidence matrix graph isomorphism graph theory Gate Smashers",
    "sub-math-t-2-1": "walk trail path circuit cycle connected graph graph theory Gate Smashers",
    "sub-math-t-2-2": "cut vertex articulation point cut edge bridge connectivity graph theory",
    "sub-math-t-2-3": "trees in graph theory definition properties spanning tree Gate Smashers",
    "sub-math-t-2-4": "binary tree definition properties types height nodes data structures Jenny's Lectures",
    "sub-math-t-3-1": "BFS and DFS graph traversal breadth first depth first search Abdul Bari",
    "sub-math-t-3-2": "Kruskal algorithm minimum spanning tree graph theory Abdul Bari",
    "sub-math-t-3-3": "Prim's algorithm minimum spanning tree graph theory Abdul Bari",
    "sub-math-t-3-4": "Dijkstra algorithm shortest path problem graph theory Abdul Bari",
    "sub-math-t-4-1": "why graph database vs relational SQL database Neo4j explained",
    "sub-math-t-4-2": "introduction to graph databases nodes relationships properties explained",
    "sub-math-t-4-3": "Neo4j tutorial Cypher query language introduction beginners",
    # ── ENGLISH LITERATURE & GRAMMAR (8 topics) ───────────────────────────
    "sub-eng-t-1-1": "Engine Trouble by R K Narayan summary themes analysis",
    "sub-eng-t-1-2": "The Gift of the Magi by O Henry summary themes irony analysis",
    "sub-eng-t-2-1": "A Red Red Rose by Robert Burns poem summary analysis literary devices",
    "sub-eng-t-2-2": "The Felling of the Banyan Tree by Dilip Chitre poem summary analysis",
    "sub-eng-t-3-1": "regular and irregular verbs English grammar explained examples",
    "sub-eng-t-3-2": "auxiliary verbs primary and modal auxiliaries English grammar",
    "sub-eng-t-3-3": "subject verb agreement concord and 12 tenses English grammar",
    "sub-eng-t-3-4": "English punctuation rules comma colon semicolon apostrophe grammar",
    # ── ENVIRONMENTAL STUDIES (13 topics) ─────────────────────────────────
    "sub-evs-t-1-1": "multidisciplinary nature of environmental studies EVS lecture",
    "sub-evs-t-1-2": "sustainability and sustainable development goals environmental studies",
    "sub-evs-t-2-1": "ecosystem structure function food chain food web ecological pyramids EVS",
    "sub-evs-t-2-2": "forest grassland desert ecosystem characteristics EVS lecture",
    "sub-evs-t-2-3": "aquatic ecosystems pond lake river ocean estuary environmental studies",
    "sub-evs-t-3-1": "land degradation soil erosion desertification land resources EVS",
    "sub-evs-t-3-2": "deforestation causes impacts mining dams biodiversity tribal communities EVS",
    "sub-evs-t-3-3": "water resources over exploitation floods droughts water conflicts EVS",
    "sub-evs-t-3-4": "renewable and non renewable energy resources solar wind biomass EVS",
    "sub-evs-t-4-1": "levels of biodiversity genetic species ecosystem biogeographic zones India EVS",
    "sub-evs-t-4-2": "India mega biodiversity nation endangered and endemic species EVS",
    "sub-evs-t-4-3": "threats to biodiversity habitat loss poaching man wildlife conflict conservation EVS",
    "sub-evs-t-4-4": "ecosystem services biodiversity conservation in-situ ex-situ EVS",
    # ── INDIAN KNOWLEDGE SYSTEM (4 topics) ────────────────────────────────
    "sub-iks-t-1-1": "Indian Knowledge System IKS introduction importance NEP 2020 lecture",
    "sub-iks-t-2-1": "Indian philosophical systems Vedic Darshana Buddhist Jain Lokayata IKS",
    "sub-iks-t-3-1": "ancient Indian astronomy Aryabhatta Varahamihira Ayurveda medicine IKS",
    "sub-iks-t-3-2": "ancient Indian architecture town planning Harappa metallurgy Wootz steel textiles IKS",
}


def http_get_text(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def parse_duration_text(text: str) -> int:
    """Parses '14:32' or '1:05:20' into seconds."""
    if not text:
        return 0
    parts = [p for p in text.strip().split(":") if p.isdigit()]
    if len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    return 0


def check_oembed(video_id: str) -> dict | None:
    """Verifies a video exists AND allows third-party iframe embedding via YouTube oEmbed."""
    oembed_url = (
        "https://www.youtube.com/oembed?url="
        + urllib.parse.quote(f"https://www.youtube.com/watch?v={video_id}", safe="")
        + "&format=json"
    )
    try:
        raw = http_get_text(oembed_url, timeout=10)
        data = json.loads(raw)
        if data.get("title") and data.get("author_name"):
            return data
    except Exception:
        return None
    return None


def search_youtube_candidates(query: str) -> list[dict]:
    """Parses ytInitialData from YouTube public search results (no API key needed)."""
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
    html = http_get_text(url, timeout=14)
    match = re.search(r"var ytInitialData\s*=\s*(\{.*?\});</script>", html, re.S)
    if not match:
        match = re.search(r"ytInitialData\"\s*:\s*(\{.*?\}),\"ytInitialPlayerResponse", html, re.S)
    if not match:
        return []

    try:
        data = json.loads(match.group(1))
    except Exception:
        return []

    candidates: list[dict] = []

    def walk(node):
        if isinstance(node, dict):
            vr = node.get("videoRenderer")
            if isinstance(vr, dict) and vr.get("videoId"):
                vid = vr["videoId"]
                title_runs = vr.get("title", {}).get("runs", [])
                title = "".join(r.get("text", "") for r in title_runs).strip()
                owner_runs = (
                    vr.get("ownerText", {}).get("runs")
                    or vr.get("longBylineText", {}).get("runs")
                    or []
                )
                channel = "".join(r.get("text", "") for r in owner_runs).strip()
                dur_str = vr.get("lengthText", {}).get("simpleText", "")
                dur_sec = parse_duration_text(dur_str)
                # Filter out livestreams (dur=0) and very short YouTube Shorts (< 90s)
                if vid and title and 90 <= dur_sec <= 4500:
                    candidates.append(
                        {
                            "youtubeId": vid,
                            "title": title,
                            "channel": channel,
                            "durationSec": dur_sec,
                        }
                    )
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return candidates[:14]


def detect_language(title: str, channel: str) -> str:
    combined = f"{title} {channel}".lower()
    hinglish_markers = (
        "hindi",
        "hinglish",
        "in hindi",
        "apna college",
        "codewithharry",
        "college wallah",
        "magnet brains",
        "wscube",
        "learn coding",
        "gate smashers",
        "hindi mein",
    )
    if any(m in combined for m in hinglish_markers):
        return "Hinglish"
    return "English"


def score_candidate(cand: dict, used_ids: set[str]) -> float:
    score = 0.0
    ch = cand["channel"].lower()
    dur = cand["durationSec"]
    if any(pref in ch for pref in PREFERRED_CHANNELS):
        score += 40.0
    # Sweet spot for focused topic lecture: 5 to 28 minutes
    if 300 <= dur <= 1680:
        score += 25.0
    elif 180 <= dur <= 2700:
        score += 12.0
    else:
        score += 2.0
    if cand["youtubeId"] in used_ids:
        score -= 50.0
    return score


def resolve_topic_video(topic: dict) -> dict:
    tid = topic["id"]
    query = TOPIC_QUERY_MAP.get(tid) or f"{topic['verbatimText'][:70]} tutorial lecture"
    cands = search_youtube_candidates(query)

    # Sort best educators & focus-friendly duration first
    ranked = sorted(cands, key=lambda c: score_candidate(c, set()), reverse=True)
    for cand in ranked[:8]:
        oe = check_oembed(cand["youtubeId"])
        if oe:
            title = str(oe.get("title") or cand["title"]).strip()
            channel = str(oe.get("author_name") or cand["channel"]).strip()
            return {
                "topicId": tid,
                "subjectId": topic["subjectId"],
                "unitId": topic["unitId"],
                "youtubeId": cand["youtubeId"],
                "title": title,
                "channel": channel,
                "durationSec": cand["durationSec"],
                "language": detect_language(title, channel),
                "verifiedEmbeddable": True,
            }

    # Fallback broader query if first search returned no embeddable hit
    fallback_q = f"{topic['verbatimText'][:55]} explained lecture"
    cands2 = search_youtube_candidates(fallback_q)
    for cand in cands2[:8]:
        oe = check_oembed(cand["youtubeId"])
        if oe:
            title = str(oe.get("title") or cand["title"]).strip()
            channel = str(oe.get("author_name") or cand["channel"]).strip()
            return {
                "topicId": tid,
                "subjectId": topic["subjectId"],
                "unitId": topic["unitId"],
                "youtubeId": cand["youtubeId"],
                "title": title,
                "channel": channel,
                "durationSec": cand["durationSec"],
                "language": detect_language(title, channel),
                "verifiedEmbeddable": True,
            }

    raise RuntimeError(f"Could not find an embeddable YouTube lecture for topic {tid}: {query}")


def verify_existing() -> int:
    if not OUT_JSON.exists():
        print("ERROR: topic_videos.json does not exist.", file=sys.stderr)
        return 1
    with SEM1_PACK.open(encoding="utf-8") as f:
        pack = json.load(f)
    academic_ids = {t["id"] for t in pack["topics"] if t["subjectId"] != "sub-pt"}

    with OUT_JSON.open(encoding="utf-8") as f:
        entries = json.load(f)

    mapped_ids = {e["topicId"] for e in entries}
    missing = sorted(academic_ids - mapped_ids)
    if missing:
        print(f"ERROR: Missing {len(missing)} topics: {missing[:10]}", file=sys.stderr)
        return 1

    broken = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        future_map = {pool.submit(check_oembed, e["youtubeId"]): e for e in entries}
        for fut in concurrent.futures.as_completed(future_map):
            entry = future_map[fut]
            if fut.result() is None:
                broken.append(entry["topicId"])

    unique_ids = len({e["youtubeId"] for e in entries})
    print(
        f"VERIFIED: {len(entries)}/{len(academic_ids)} academic topics mapped | "
        f"{unique_ids} unique YouTube IDs | {len(broken)} broken/non-embeddable."
    )
    if broken:
        print("BROKEN TOPICS:", broken, file=sys.stderr)
        return 1
    return 0


def main() -> int:
    if "--verify" in sys.argv:
        return verify_existing()

    with SEM1_PACK.open(encoding="utf-8") as f:
        pack = json.load(f)

    academic_topics = [t for t in pack["topics"] if t["subjectId"] != "sub-pt"]
    print(f"Curating & oEmbed-verifying lectures for {len(academic_topics)} academic topics...")

    results_by_id: dict[str, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        future_to_topic = {pool.submit(resolve_topic_video, t): t for t in academic_topics}
        done = 0
        for fut in concurrent.futures.as_completed(future_to_topic):
            t = future_to_topic[fut]
            res = fut.result()
            results_by_id[t["id"]] = res
            done += 1
            if done % 15 == 0 or done == len(academic_topics):
                print(f"  [{done}/{len(academic_topics)}] verified -> {res['topicId']} ({res['channel']})")

    ordered = [results_by_id[t["id"]] for t in academic_topics]
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(ordered, f, indent=2, ensure_ascii=False)

    size_kb = OUT_JSON.stat().st_size / 1024
    unique_ids = len({e["youtubeId"] for e in ordered})
    print(
        f"DONE: Wrote {len(ordered)} verified embeddable topic lectures to {OUT_JSON.name} "
        f"({size_kb:.1f} KB, {unique_ids} unique YouTube videos)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
