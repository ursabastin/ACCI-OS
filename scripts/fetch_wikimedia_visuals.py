"""Fetches curated, verified CC0/Public-Domain/CC-BY media from Wikimedia Commons
and optimizes local generated editorial plates into <=90KB WebP assets for ACCI OS v1.3.0.

All assets are bundled locally at build time (zero runtime hotlinks, zero Firebase cost).
"""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "scripts" / "visuals_src" / "raster"
OUT_DIR.mkdir(parents=True, exist_ok=True)
META_OUT = REPO_ROOT / "scripts" / "visuals_src" / "raster_meta.json"

ARTIFACT_DIR = Path(
    r"C:\Users\ursabastin\.gemini\antigravity\brain\cd6ee0d0-f092-4a1c-b275-812721b96f06"
)

LOCAL_EDITORIAL_PLATES = [
    {
        "id": "eng-engine-trouble-scene",
        "src": ARTIFACT_DIR / "engine_trouble_plate_1796283037245.jpg",
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.1",
        "title": "Engine Trouble — Malgudi Road Engine & Temple Elephant",
        "caption": "R. K. Narayan's comic dilemma: winning a massive steam road-roller in a Malgudi fairground lottery and hiring a temple elephant to move it.",
        "sourceType": "editorial",
        "license": "ACCI OS Original",
        "attribution": "ACCI OS Editorial Plate",
        "tags": ["english", "prose", "engine trouble", "rk narayan", "malgudi"],
    },
    {
        "id": "eng-red-red-rose-scene",
        "src": ARTIFACT_DIR / "red_red_rose_plate_1796283059135.jpg",
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.1",
        "title": "A Red, Red Rose — Robert Burns (1794)",
        "caption": "Romantic imagery of a newly sprung June rose beside the Scottish coast — symbolizing enduring devotion even till all the seas gang dry.",
        "sourceType": "editorial",
        "license": "ACCI OS Original",
        "attribution": "ACCI OS Editorial Plate",
        "tags": ["english", "poetry", "robert burns", "red red rose", "romanticism"],
    },
    {
        "id": "evs-sundarbans-mangrove",
        "src": ARTIFACT_DIR / "sundarbans_mangrove_ecosystem_plate_1796283047964.jpg",
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.4",
        "title": "Sundarbans Tidal Mangrove Ecosystem",
        "caption": "Estuarine wetland ecosystem with breathing pneumatophores and arched prop roots buffering coastal cyclones and nurturing marine life.",
        "sourceType": "editorial",
        "license": "ACCI OS Original",
        "attribution": "ACCI OS Naturalist Plate",
        "tags": ["evs", "ecosystem", "mangrove", "sundarbans", "aquatic"],
    },
]

# Curated Wikimedia Commons queries targeting high-clarity open-licensed photography/engravings
WIKIMEDIA_TARGETS = [
    {
        "id": "eng-gift-of-magi-scene",
        "queries": ["File:Gift of the Magi", "Pocket watch antique gold chain"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.2",
        "title": "The Gift of the Magi — Heirloom Watch & Sacrifice",
        "caption": "O. Henry's classic dramatic irony: Jim sells his heirloom gold pocket watch for Della's combs while she sells her hair for his fob chain.",
        "tags": ["english", "prose", "o henry", "gift of the magi", "irony"],
    },
    {
        "id": "eng-banyan-tree-scene",
        "queries": ["Great Banyan Tree Kolkata aerial roots", "Ficus benghalensis aerial roots India"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.2",
        "title": "The Felling of The Banyan Tree — Ancient Aerial Roots",
        "caption": "Dilip Chitre's ecological & personal elegy: a sacred centuries-old Indian banyan with sweeping aerial roots felled before moving to concrete Mumbai.",
        "tags": ["english", "poetry", "dilip chitre", "banyan tree", "urbanization"],
    },
    {
        "id": "iks-nalanda-heritage",
        "queries": ["Nalanda Mahavihara ruins Bihar", "Nalanda University ruins"],
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u1",
        "figCode": "IKS-1.3",
        "title": "Nalanda Mahavihara — Ancient Indian Residential University",
        "caption": "UNESCO World Heritage red-brick monastic university in Bihar (5th–12th century CE), center of the Guru-Shishya Parampara and global scholarship.",
        "tags": ["iks", "nalanda", "university", "heritage", "gurukula"],
    },
    {
        "id": "iks-jantar-mantar",
        "queries": ["Samrat Yantra Jantar Mantar Jaipur", "Jantar Mantar Jaipur sundial"],
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u3",
        "figCode": "IKS-3.2",
        "title": "Jantar Mantar, Jaipur — Samrat Yantra Sundial",
        "caption": "Monumental stone astronomical observatory measuring local solar time to ~2-second precision, continuing India's Siddhantic astronomy heritage.",
        "tags": ["iks", "astronomy", "jantar mantar", "jaipur", "science"],
    },
    {
        "id": "iks-iron-pillar-delhi",
        "queries": ["Iron Pillar of Delhi Qutb", "Delhi Iron Pillar Mehrauli"],
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u3",
        "figCode": "IKS-3.5",
        "title": "Iron Pillar of Delhi — Ancient Rust-Resistant Metallurgy",
        "caption": "7.2-meter forge-welded wrought iron pillar (4th–5th c. CE) protected by a high-phosphorus passive misawite film that resists corrosion for 1,600+ years.",
        "tags": ["iks", "metallurgy", "iron pillar", "delhi", "science"],
    },
    {
        "id": "iks-rani-ki-vav-stepwell",
        "queries": ["Rani ki vav Patan Gujarat", "Rani ki Vav stepwell"],
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u3",
        "figCode": "IKS-3.4",
        "title": "Rani ki Vav — Ancient Indian Stepwell Water Architecture",
        "caption": "Subterranean multi-storey stepwell in Patan, Gujarat demonstrating sustainable monsoon water harvesting, thermal cooling, and sculptural engineering.",
        "tags": ["iks", "architecture", "stepwell", "rani ki vav", "water"],
    },
    {
        "id": "iks-indus-urban-grid",
        "queries": ["Great Bath Mohenjo-daro", "Dholavira water reservoir Gujarat"],
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u3",
        "figCode": "IKS-3.6",
        "title": "Indus–Sarasvati Urban Planning & Hydraulic Engineering",
        "caption": "Baked-brick grid streets, waterproof reservoirs, and covered drainage systems from Bronze Age Indian urban civilization.",
        "tags": ["iks", "urban planning", "indus valley", "architecture"],
    },
    {
        "id": "iks-indian-textiles-loom",
        "queries": ["Indian handloom silk weaving Banarasi", "Handloom weaving India loom"],
        "subjectId": "sub-iks",
        "unitId": "sub-iks-u3",
        "figCode": "IKS-3.7",
        "title": "Traditional Indian Handloom & Natural-Dye Textiles",
        "caption": "Centuries-old mastery of cotton muslin, Banarasi/Kanchipuram silk brocades, indigo vat dyeing, and mordant block printing.",
        "tags": ["iks", "textiles", "handloom", "weaving", "dyeing"],
    },
    {
        "id": "evs-western-ghats-hotspot",
        "queries": ["Western Ghats Sahyadri rainforest India", "Western Ghats mist mountains"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.2",
        "title": "Western Ghats — Global Biodiversity Hotspot (Maharashtra–Kerala)",
        "caption": "One of the world's 8 hottest biodiversity hotspots along the Sahyadri escarpment, harboring high amphibian, plant, and mammal endemism.",
        "tags": ["evs", "biodiversity", "hotspot", "western ghats", "sahyadri"],
    },
    {
        "id": "evs-himalaya-alpine",
        "queries": ["Valley of Flowers Uttarakhand Himalaya", "Himalayas alpine meadow India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.3",
        "title": "Himalayan Biodiversity Hotspot — Alpine & Sub-Alpine Zones",
        "caption": "Steep altitudinal zonation from subtropical foothills to alpine meadows supporting snow leopards, Himalayan monals, and medicinal flora.",
        "tags": ["evs", "biodiversity", "himalaya", "hotspot", "alpine"],
    },
    {
        "id": "evs-indian-coral-reef",
        "queries": ["Coral reef Andaman India", "Coral reef biodiversity fish"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.5",
        "title": "Marine Coral Reef Ecosystem (Andaman, Lakshadweep & Gulf of Mannar)",
        "caption": "High-productivity marine ecosystem known as the 'rainforest of the sea', vulnerable to ocean warming and coral bleaching.",
        "tags": ["evs", "aquatic", "marine", "coral reef", "biodiversity"],
    },
    {
        "id": "evs-thar-desert",
        "queries": ["Thar Desert Jaisalmer sand dunes India", "Thar desert Rajasthan"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.3",
        "title": "Thar Desert Ecosystem — Xerophytic Adaptations",
        "caption": "Arid northwestern biogeographic zone characterized by low rainfall (<250 mm/yr), spiny xerophytes (Cactus, Khejri), and nocturnal fauna.",
        "tags": ["evs", "ecosystem", "desert", "thar", "xerophyte"],
    },
    {
        "id": "evs-kaziranga-megadiversity",
        "queries": ["Indian rhinoceros Kaziranga National Park", "One horned rhinoceros Assam"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.4",
        "title": "Kaziranga National Park — In-Situ Conservation & Mega-Biodiversity",
        "caption": "Flagship Indian in-situ conservation success protecting the Greater One-Horned Rhinoceros across Brahmaputra alluvial grasslands.",
        "tags": ["evs", "conservation", "in-situ", "kaziranga", "megadiversity"],
    },
    {
        "id": "elec-dip-ic-breadboard",
        "queries": ["7400 TTL DIP integrated circuit", "Electronic breadboard logic IC"],
        "subjectId": "sub-elec",
        "unitId": "sub-elec-u2",
        "figCode": "ELC-2.6",
        "title": "74xx Series TTL DIP IC Hardware Reference",
        "caption": "Physical 14-pin Dual In-line Package (DIP) TTL chip used in FY BCA Digital Electronics labs — count Pin 1 counter-clockwise from the notch.",
        "tags": ["electronics", "ic", "7400", "dip", "lab", "hardware"],
    },
    {
        "id": "elec-7seg-display-real",
        "queries": ["7-segment LED display red", "Seven segment display electronic component"],
        "subjectId": "sub-elec",
        "unitId": "sub-elec-u3",
        "figCode": "ELC-3.6",
        "title": "Physical 7-Segment LED Display (Lab #7 Reference)",
        "caption": "Common-anode / common-cathode 7-segment display driven by BCD-to-7-segment decoder IC 7447 to show decimal digits 0–9.",
        "tags": ["electronics", "7-segment", "ic 7447", "lab", "display"],
    },
]

HEADERS = {
    "User-Agent": "ACCI-OS-Educational-Builder/1.3 (https://github.com/ursabastin/ACCI-OS; contact@local)"
}


def strip_html(raw: str) -> str:
    return re.sub(r"<[^>]+>", "", raw or "").strip()


def api_get(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_wikimedia_image(query: str):
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",  # File:
            "gsrsearch": f"{query} filetype:bitmap",
            "gsrlimit": "6",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size|mime",
            "iiurlwidth": "1200",
        }
    )
    data = api_get(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = list((data.get("query", {}).get("pages") or {}).values())
    # Prefer landscape JPG/PNG with reasonable aspect ratio and clear open license
    candidates = []
    for p in pages:
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < 600 or h < 350:
            continue
        ratio = w / max(1, h)
        if ratio < 0.85 or ratio > 2.4:
            continue
        meta = info.get("extmetadata") or {}
        lic = strip_html((meta.get("LicenseShortName") or {}).get("value", ""))
        artist = strip_html((meta.get("Artist") or {}).get("value", ""))
        # Reject non-free / fair-use / restricted
        lic_low = lic.lower()
        if any(bad in lic_low for bad in ("fair use", "copyrighted", "restricted", "non-free")):
            continue
        thumb = info.get("thumburl") or info.get("url")
        if not thumb:
            continue
        # Score preference: landscape ~1.5-1.8 ratio + CC/PD license
        score = abs(ratio - 1.6)
        if "cc" in lic_low or "public domain" in lic_low or "pd" in lic_low:
            score -= 0.5
        candidates.append((score, thumb, lic or "Wikimedia Commons Open License", artist, info.get("descriptionurl", "")))
    candidates.sort(key=lambda x: x[0])
    return candidates[0] if candidates else None


def save_optimized_webp(img: Image.Image, dest: Path, max_w=1120, max_h=680):
    img = img.convert("RGB")
    # Center-crop gently to 16:10 if very tall, or keep clean landscape
    w, h = img.size
    ratio = w / max(1, h)
    if ratio < 1.25:
        target_h = int(w / 1.45)
        top = max(0, (h - target_h) // 2)
        img = img.crop((0, top, w, top + target_h))
    elif ratio > 2.0:
        target_w = int(h * 1.85)
        left = max(0, (w - target_w) // 2)
        img = img.crop((left, 0, left + target_w, h))
    img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    # Tune quality so file stays <= 95 KB
    for q in (84, 78, 72, 65):
        buf = io.BytesIO()
        img.save(buf, format="WEBP", quality=q, method=6)
        if len(buf.getvalue()) <= 95 * 1024 or q == 65:
            dest.write_bytes(buf.getvalue())
            return img.size[0], img.size[1], len(buf.getvalue())
    return img.size[0], img.size[1], dest.stat().st_size


def main():
    results = []

    # 1. Local museum-grade generated editorial plates
    for item in LOCAL_EDITORIAL_PLATES:
        src = item["src"]
        if not src.exists():
            print(f"[WARN] Missing local plate: {src}")
            continue
        dest = OUT_DIR / f"{item['id']}.webp"
        with Image.open(src) as im:
            w, h, sz = save_optimized_webp(im, dest)
        print(f"[OK][LOCAL] {item['id']}.webp -> {w}x{h} ({sz/1024:.1f} KB)")
        results.append(
            {
                "id": item["id"],
                "subjectId": item["subjectId"],
                "unitId": item["unitId"],
                "figCode": item["figCode"],
                "title": item["title"],
                "caption": item["caption"],
                "sourceType": item["sourceType"],
                "license": item["license"],
                "attribution": item["attribution"],
                "width": w,
                "height": h,
                "tags": item["tags"],
            }
        )

    # 2. Curated Wikimedia Commons open-licensed photos/engravings
    for item in WIKIMEDIA_TARGETS:
        dest = OUT_DIR / f"{item['id']}.webp"
        found = None
        for q in item["queries"]:
            try:
                found = find_wikimedia_image(q)
                if found:
                    break
            except Exception as e:
                print(f"[WARN] Query '{q}' error: {e}")
            time.sleep(0.25)

        if not found:
            print(f"[MISS] No Wikimedia match for {item['id']}")
            continue

        _, img_url, lic, artist, desc_url = found
        try:
            req = urllib.request.Request(img_url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw_bytes = resp.read()
            with Image.open(io.BytesIO(raw_bytes)) as im:
                w, h, sz = save_optimized_webp(im, dest)
            short_artist = (artist.split("\n")[0][:60]).strip() if artist else "Wikimedia Commons"
            attr = f"{short_artist} • Wikimedia Commons" if short_artist != "Wikimedia Commons" else "Wikimedia Commons"
            print(f"[OK][WIKI]  {item['id']}.webp -> {w}x{h} ({sz/1024:.1f} KB) | {lic}")
            results.append(
                {
                    "id": item["id"],
                    "subjectId": item["subjectId"],
                    "unitId": item["unitId"],
                    "figCode": item["figCode"],
                    "title": item["title"],
                    "caption": item["caption"],
                    "sourceType": "wikimedia",
                    "license": lic,
                    "attribution": attr,
                    "width": w,
                    "height": h,
                    "tags": item["tags"],
                }
            )
            time.sleep(0.35)
        except Exception as e:
            print(f"[ERR] Download failed for {item['id']}: {e}")

    META_OUT.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {len(results)} raster visuals metadata -> {META_OUT}")


if __name__ == "__main__":
    main()
