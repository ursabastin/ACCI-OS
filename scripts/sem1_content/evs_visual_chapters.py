"""Transforms raw VEC_EVS_Verbatim slide transcripts into clean, thematic, visually rich
study chapters for ACCI OS v1.4.0 WITHOUT modifying any files in VEC_EVS_Verbatim/ on disk.

- Strips every `## Slide N`, `**[Visual Infographic / Diagram Text — Transcribed Verbatim]**`,
  and raw `Scene Labels:` metadata clutter.
- Groups consecutive syllabus facts under clean thematic section headings.
- Embeds real-world Wikimedia Commons photography & ecological diagrams right where each
  real-world concept is explained (optimized for place- and emotion-anchored visual memory).
"""
import re


def _clean_slide_text(raw: str) -> str:
    """Strips slide-number headers and PPTX metadata lines while preserving all real study facts."""
    text = raw.replace("\r\n", "\n")
    # Remove HTML comments
    text = re.sub(r"<!--[\s\S]*?-->", "", text)
    # Remove top metadata header block lines (Source File / Total Slides / Extraction Mode)
    lines = text.split("\n")
    out = []
    prev_heading = ""
    skip_title_banner = True
    for raw_line in lines:
        line = raw_line.strip()
        if re.match(r"^-\s*\*\*(Source File|Total Slides|Extraction Mode|Generated Companion)", line, re.I):
            continue
        # Remove raw `## Slide 12` / `### Slide 12` / `## Slide 4 — ...` markers
        slide_m = re.match(r"^#{1,4}\s*Slide\s+\d+\s*(?:[—–:\-]\s*(.*))?$", line, re.I)
        if slide_m:
            sub = (slide_m.group(1) or "").strip()
            if sub and sub.lower() != prev_heading.lower():
                out.append(f"\n### {sub}\n")
                prev_heading = sub
            continue
        # Remove PPTX visual transcription scaffolding lines
        if re.match(r"^\*\*\[Visual Infographic\s*/\s*Diagram Text.*\]\*\*$", line, re.I):
            continue
        if re.match(r"^Scene Labels\s*:", line, re.I):
            continue
        if re.match(r"^(DR\.\s*SONAWANE|ENVIRONMENT\s*SCIENCE|MODULE\s*\d+|THANK\s*YOU!?)$", line, re.I):
            continue
        # Deduplicate repeated consecutive headings (PPTX cover slides often repeat title)
        if line and prev_heading and line.lower().rstrip("?:") == prev_heading.lower().rstrip("?:"):
            continue
        # Convert standalone short Title-Case question lines (e.g. "What is Environment?") into clean H3
        if (
            not line.startswith("#")
            and not line.startswith("-")
            and not line.startswith("*")
            and not line.startswith("|")
            and not line.startswith(">")
            and 8 <= len(line) <= 72
            and (line.endswith("?") or re.match(r"^[A-Z][A-Za-z0-9\s,&/\-()]+:$", line))
            and not re.match(r"^(Definition|Examples?|Note|Key|Formula)\s*:", line, re.I)
        ):
            clean_h = line.rstrip(":").strip()
            if clean_h.lower() != prev_heading.lower():
                out.append(f"\n### {clean_h}\n")
                prev_heading = clean_h
            continue

        if skip_title_banner and line == "---":
            skip_title_banner = False
            continue
        out.append(raw_line)

    cleaned = "\n".join(out)
    # Collapse 3+ blank lines to 2
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


def _inject_visual_near_keyword(md: str, pattern: str, vid: str, alt: str) -> str:
    """Places `![alt](visual://<vid>)` cleanly right before/after the matching topic paragraph."""
    tag = f"visual://{vid}"
    if tag in md:
        return md
    m = re.search(pattern, md, flags=re.IGNORECASE | re.MULTILINE)
    if not m:
        return md + f"\n\n![{alt}]({tag})\n"
    # Advance to end of the matched line
    line_end = md.find("\n", m.end())
    if line_end == -1:
        line_end = len(md)
    return md[:line_end] + f"\n\n![{alt}]({tag})\n" + md[line_end:]


# Real-world place & ecosystem photographic gallery anchors per EVS note
EVS_VISUAL_PLAN = {
    "note-evs-m1": {
        "lead": (
            "> **Visual Memory Guide (Module 1):** *Picture Earth's living biosphere from orbit, then zoom into a sunlit mountain stream where abiotic elements (sunlight, water, rocks) meet living trees and wildlife.*\n\n"
            "![Earth's Biosphere, Atmosphere & Hydrosphere](visual://evs-earth-biosphere)\n"
        ),
        "anchors": [
            (r"Abiotic\s+Factors|Biotic\s+Factors|living\s+and\s+non-living", "evs-abiotic-biotic-stream", "Abiotic & Biotic Components Interacting in Nature"),
            (r"Multidisciplinary|interdisciplinary", "evs-multidisciplinary-wheel", "Multidisciplinary Nature of Environmental Studies"),
        ],
    },
    "note-evs-m2p1": {
        "lead": (
            "> **Visual Memory Guide (Module 2 — Terrestrial Ecosystems):** *Anchor each biome to a real Indian landscape: misty rainforest canopies, golden monsoon teak forests, snowy Himalayan pines, open Terai grasslands, and Thar desert dunes.*\n\n"
            "![Ecological Pyramids & 10% Energy Law](visual://evs-ecological-pyramids)\n"
        ),
        "anchors": [
            (r"Food\s+Web|Food\s+Chain|Biogeochemical|Nutrient", "evs-food-web-cycles", "Food Web & Closed Biogeochemical Cycles"),
            (r"Tropical\s+Rain|Evergreen\s+Forest|Forest\s+Ecosystem", "evs-tropical-rainforest", "Tropical Evergreen Rainforest — Multi-Layered Canopy"),
            (r"Deciduous|Monsoon\s+Forest|Teak|Sal", "evs-deciduous-forest", "Tropical Deciduous (Monsoon) Forest"),
            (r"Coniferous|Temperate\s+Forest|Pine|Deodar", "evs-coniferous-forest", "Temperate Coniferous Forest — Himalayan Pine & Deodar"),
            (r"Grassland|Savanna|Grazing", "evs-grassland-savanna", "Grassland Ecosystem — Open Grazing Food Chain"),
            (r"Desert\s+Ecosystem|Thar|Arid", "evs-thar-desert", "Thar Desert Ecosystem — Sand Dunes"),
            (r"Xerophyt|Cactus|Spines|Transpiration", "evs-desert-xerophyte", "Xerophytic Plant Adaptations in Arid Deserts"),
        ],
    },
    "note-evs-m2p2": {
        "lead": (
            "> **Visual Memory Guide (Module 2 — Aquatic Ecosystems):** *Follow water from fast-flowing Himalayan rivers (lotic) to calm lakes and Ramsar wetlands (lentic), into Sundarbans mangrove estuaries, and out to vibrant coral reefs.*\n\n"
            "![Lotic Freshwater Ecosystem — Flowing River](visual://evs-freshwater-river)\n"
        ),
        "anchors": [
            (r"Lake|Pond|Lentic|Wetland|Marsh", "evs-lake-wetland", "Lentic Lake & Wetland Ecosystem"),
            (r"Mangrove|Estuar|Sundarban", "evs-sundarbans-mangrove", "Sundarbans Tidal Mangrove Ecosystem"),
            (r"Coral|Marine|Ocean", "evs-indian-coral-reef", "Marine Coral Reef Ecosystem (Andaman & Lakshadweep)"),
        ],
    },
    "note-evs-m3": {
        "lead": (
            "> **Visual Memory Guide (Module 3 — Natural Resources):** *Contrast scars of deforestation, topsoil gullies, and coal pits against clean solar parks, wind farms, dams, and rainwater watershed conservation.*\n\n"
            "![Renewable vs Non-Renewable Energy Resources](visual://evs-renewable-vs-nonrenewable)\n"
        ),
        "anchors": [
            (r"Deforestation|Soil\s+Erosion|Land\s+Degradation", "evs-deforestation-erosion", "Deforestation & Topsoil Erosion"),
            (r"Dam|Hydro|River|Water\s+Resource", "evs-hydro-dam", "Large Dams & Hydroelectric Water Resources"),
            (r"Watershed|Rainwater|Harvesting|Groundwater", "evs-rainwater-watershed", "Watershed Management & Rainwater Harvesting"),
            (r"Solar|Wind|Renewable\s+Energy", "evs-solar-wind-renewable", "Clean Renewable Energy — Solar & Wind Power"),
            (r"Coal|Petroleum|Fossil|Non-Renewable", "evs-coal-mining-fossil", "Non-Renewable Fossil Fuels — Open-Cast Coal Mining"),
        ],
    },
    "note-evs-m4p1": {
        "lead": (
            "> **Visual Memory Guide (Module 4 — Biodiversity & Hotspots):** *Walk through India's 10 biogeographic zones and 4 global hotspots: misty Sahyadri Western Ghats, snowy Himalayas, Northeast Indo-Burma hills, and Andaman islands.*\n\n"
            "![India's 10 Biogeographic Zones & 4 Global Hotspots](visual://evs-india-biogeo-hotspots)\n"
        ),
        "anchors": [
            (r"Western\s+Ghats|Sahyadri", "evs-western-ghats-hotspot", "Western Ghats Biodiversity Hotspot"),
            (r"Himalaya|Alpine", "evs-himalaya-alpine", "Himalayan Biodiversity Hotspot"),
            (r"Indo-Burma|North[\s-]?East", "evs-indo-burma-hotspot", "Indo-Burma Biodiversity Hotspot — Northeast India"),
            (r"Nilgiri|Endemic", "evs-nilgiri-tahr", "Nilgiri Tahr — Endemic Western Ghats Species"),
        ],
    },
    "note-evs-m4p2": {
        "lead": (
            "> **Visual Memory Guide (Module 4 — Mega-Biodiversity India):** *Remember India's iconic megadiversity through real flagship animals in their home habitats: Kaziranga Rhino, Bengal Tiger, Gir Asiatic Lion, Snow Leopard, and Odisha Olive Ridley Turtles.*\n\n"
            "![Kaziranga National Park — Greater One-Horned Rhinoceros](visual://evs-kaziranga-megadiversity)\n"
        ),
        "anchors": [
            (r"Tiger|Mammal|Fauna|Predator", "evs-bengal-tiger", "Royal Bengal Tiger — Project Tiger Flagship Species"),
            (r"Lion|Gir|Endemic|Gujarat", "evs-asiatic-lion-gir", "Asiatic Lion — Endemic to Gir Forest, Gujarat"),
            (r"Snow\s+Leopard|Alpine|Mountain|Trans-Himalaya", "evs-snow-leopard", "Snow Leopard — High-Altitude Himalayan Predator"),
            (r"Turtle|Marine|Coastal|Reptile", "evs-olive-ridley-turtle", "Olive Ridley Sea Turtles — Coastal Marine Biodiversity"),
        ],
    },
    "note-evs-m4p3": {
        "lead": (
            "> **Visual Memory Guide (Module 4 — Threats & Conservation):** *Contrast real habitat pollution threats against protected in-situ reserves and ex-situ seed banks/botanical gardens.*\n\n"
            "![In-Situ vs Ex-Situ Conservation & 6 Biodiversity Values](visual://evs-conservation-values)\n"
        ),
        "anchors": [
            (r"Threat|Habitat\s+Loss|Pollution|Poaching", "evs-air-water-pollution", "Threats to Biodiversity — Habitat Loss & Pollution"),
            (r"Ex-?situ|Seed\s+Bank|Botanical\s+Garden", "evs-seed-bank-exsitu", "Ex-Situ Conservation — Seed Banks & Botanical Gardens"),
        ],
    },
}


def transform_evs_note(note_id: str, raw_markdown: str, clean_title: str) -> str:
    """Produces a clean, slide-free thematic chapter packed with real-world visuals."""
    body = _clean_slide_text(raw_markdown)
    # Remove any duplicate original H1 and prepend crisp chapter title
    body = re.sub(r"^#\s+.*$", "", body, count=1, flags=re.MULTILINE).lstrip("\n")
    plan = EVS_VISUAL_PLAN.get(note_id, {})
    lead = plan.get("lead", "")
    md = f"# {clean_title}\n\n{lead}\n{body}"
    for pat, vid, alt in plan.get("anchors", []):
        md = _inject_visual_near_keyword(md, pat, vid, alt)
    # Final safety guard: ensure ZERO `## Slide N` headers survive
    assert not re.search(r"^#{1,4}\s*Slide\s+\d+\b", md, flags=re.MULTILINE | re.IGNORECASE), (
        f"Raw Slide header leaked in {note_id}"
    )
    return md
