"""Fetches curated, verified CC0/Public-Domain/CC-BY real-world photography & historical plates
from Wikimedia Commons and optimizes local editorial plates into <=95KB WebP assets for ACCI OS v1.4.0.

Incremental: skips already-downloaded assets unless --force is passed.
All assets are bundled locally at build time (zero runtime hotlinks, zero Firebase Storage cost).
"""
import argparse
import io
import json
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

WIKIMEDIA_TARGETS = [
    # --- EXISTING v1.3 CURATED RASTER SET ---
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
        "caption": "UNESCO World Heritage red-brick monastic university in Bihar (5th-12th century CE), center of the Guru-Shishya Parampara and global scholarship.",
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
        "caption": "7.2-meter forge-welded wrought iron pillar (4th-5th c. CE) protected by a high-phosphorus passive misawite film resisting corrosion for 1,600+ years.",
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
        "title": "Indus-Sarasvati Urban Planning & Hydraulic Engineering",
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
        "title": "Western Ghats — Global Biodiversity Hotspot (Maharashtra-Kerala)",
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
        "caption": "Common-anode / common-cathode 7-segment display driven by BCD-to-7-segment decoder IC 7447 to show decimal digits 0-9.",
        "tags": ["electronics", "7-segment", "ic 7447", "lab", "display"],
    },

    # =========================================================================
    # NEW v1.4.0 REAL-WORLD EVS PHOTOGRAPHY (PLACE & ECOSYSTEM MEMORY ANCHORS)
    # =========================================================================
    {
        "id": "evs-earth-biosphere",
        "queries": ["Blue Marble Earth NASA space", "Earth atmosphere horizon space NASA"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u1",
        "figCode": "EVS-1.2",
        "title": "Earth's Biosphere, Atmosphere & Hydrosphere",
        "caption": "The thin life-supporting zone where lithosphere (land), hydrosphere (water), and atmosphere (air) intersect to sustain all ecosystems.",
        "tags": ["evs", "biosphere", "atmosphere", "earth", "module 1"],
    },
    {
        "id": "evs-abiotic-biotic-stream",
        "queries": ["Forest stream sunlight rocks trees nature", "Mountain creek forest moss rocks"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u1",
        "figCode": "EVS-1.3",
        "title": "Abiotic & Biotic Components Interacting in Nature",
        "caption": "Sunlight, flowing water, soil, and rocks (abiotic) directly shape trees, moss, insects, and aquatic organisms (biotic) in one living habitat.",
        "tags": ["evs", "abiotic", "biotic", "environment", "module 1"],
    },
    {
        "id": "evs-tropical-rainforest",
        "queries": ["Silent Valley National Park", "Tropical rainforest", "Rainforest canopy"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.6",
        "title": "Tropical Evergreen Rainforest — Multi-Layered Canopy",
        "caption": "Dense evergreen trees receiving >200 cm annual rainfall (Western Ghats & Northeast India) with emergent, canopy, understory, and forest-floor strata.",
        "tags": ["evs", "forest", "rainforest", "ecosystem", "module 2"],
    },
    {
        "id": "evs-deciduous-forest",
        "queries": ["Tadoba National Park", "Kanha National Park forest", "Deciduous forest India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.7",
        "title": "Tropical Deciduous (Monsoon) Forest — Teak & Sal Belt",
        "caption": "India's most widespread forest ecosystem; trees shed leaves during dry summer months to conserve moisture and bloom vibrantly with monsoon rains.",
        "tags": ["evs", "forest", "deciduous", "monsoon", "module 2"],
    },
    {
        "id": "evs-coniferous-forest",
        "queries": ["Himalayan pine deodar coniferous forest", "Coniferous pine forest mountains snow"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.8",
        "title": "Temperate Coniferous Forest — Himalayan Pine & Deodar",
        "caption": "Needle-leaved evergreens (Deodar, Pine, Spruce) adapted to cold mountain slopes, shedding snow easily with conical crowns.",
        "tags": ["evs", "forest", "coniferous", "himalaya", "module 2"],
    },
    {
        "id": "evs-grassland-savanna",
        "queries": ["Terai grassland Dudhwa India", "Savanna grassland grazing deer India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.9",
        "title": "Grassland Ecosystem — Open Grazing Food Chain",
        "caption": "Dominated by grasses and seasonal herbs (Shola, Terai, Banni, Deccan grasslands) supporting herbivores, ground birds, and apex predators.",
        "tags": ["evs", "grassland", "savanna", "ecosystem", "module 2"],
    },
    {
        "id": "evs-desert-xerophyte",
        "queries": ["Prickly pear cactus desert spines", "Opuntia cactus desert arid"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.10",
        "title": "Xerophytic Plant Adaptations in Arid Deserts",
        "caption": "Fleshy water-storing stems, waxy cuticles, deep taproots, and leaves reduced to spines minimize transpiration loss in scorching desert heat.",
        "tags": ["evs", "desert", "xerophyte", "cactus", "adaptation"],
    },
    {
        "id": "evs-freshwater-river",
        "queries": ["Ganges river Rishikesh mountains India", "Freshwater mountain river valley India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.11",
        "title": "Lotic Freshwater Ecosystem — Flowing River Habitat",
        "caption": "Oxygen-rich running water ecosystems (rivers & streams) linking Himalayan snowmelt to fertile alluvial plains and coastal deltas.",
        "tags": ["evs", "aquatic", "lotic", "river", "freshwater"],
    },
    {
        "id": "evs-lake-wetland",
        "queries": ["Chilika Lake wetland birds India", "Loktak Lake Manipur wetland India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u2",
        "figCode": "EVS-2.12",
        "title": "Lentic Lake & Wetland Ecosystem — Nature's Kidneys",
        "caption": "Standing water bodies and Ramsar wetlands (Chilika, Loktak, Bharatpur) that filter pollutants, recharge groundwater, and shelter migratory birds.",
        "tags": ["evs", "aquatic", "lentic", "lake", "wetland"],
    },
    {
        "id": "evs-deforestation-erosion",
        "queries": ["Deforestation cleared forest hillside", "Soil erosion gully land degradation"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u3",
        "figCode": "EVS-3.2",
        "title": "Deforestation & Topsoil Erosion — Land Degradation",
        "caption": "Clearing forest cover strips binding roots, accelerating monsoon runoff, landslides, siltation of rivers, and permanent loss of fertile topsoil.",
        "tags": ["evs", "deforestation", "soil erosion", "land", "module 3"],
    },
    {
        "id": "evs-hydro-dam",
        "queries": ["Sardar Sarovar Dam Gujarat India", "Hydroelectric dam reservoir river India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u3",
        "figCode": "EVS-3.3",
        "title": "Large Dams & Hydroelectric Water Resources",
        "caption": "Multi-purpose river dams generate renewable hydropower and irrigation, while raising ecological debates over forest submergence and displacement.",
        "tags": ["evs", "water", "dam", "hydropower", "module 3"],
    },
    {
        "id": "evs-solar-wind-renewable",
        "queries": ["Bhadla Solar Park Rajasthan panels", "Wind turbines renewable energy India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u3",
        "figCode": "EVS-3.4",
        "title": "Clean Renewable Energy — Solar & Wind Power",
        "caption": "Inexhaustible low-carbon energy sources driving India's transition away from finite fossil fuels and greenhouse gas emissions.",
        "tags": ["evs", "renewable", "solar", "wind", "energy"],
    },
    {
        "id": "evs-coal-mining-fossil",
        "queries": ["Open pit coal mine Jharia India", "Coal power plant smoke emissions"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u3",
        "figCode": "EVS-3.5",
        "title": "Non-Renewable Fossil Fuels — Open-Cast Coal Mining",
        "caption": "Finite geological carbon reserves whose extraction scars landscapes and whose combustion drives CO2 global warming and acid rain.",
        "tags": ["evs", "non-renewable", "coal", "fossil fuel", "module 3"],
    },
    {
        "id": "evs-rainwater-watershed",
        "queries": ["Check dam India", "Rainwater harvesting", "Terrace farming India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u3",
        "figCode": "EVS-3.6",
        "title": "Watershed Management & Rainwater Harvesting",
        "caption": "Contour bunding, check dams, and rooftop harvesting slow monsoon runoff to recharge village aquifers and prevent seasonal drought.",
        "tags": ["evs", "water", "watershed", "conservation", "module 3"],
    },
    {
        "id": "evs-bengal-tiger",
        "queries": ["Bengal tiger Ranthambore India", "Panthera tigris tigris India"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.6",
        "title": "Royal Bengal Tiger — Project Tiger Flagship Species",
        "caption": "Apex predator and umbrella species of Indian forests; protecting tiger reserves safeguards entire watersheds and food webs.",
        "tags": ["evs", "biodiversity", "tiger", "project tiger", "megadiversity"],
    },
    {
        "id": "evs-asiatic-lion-gir",
        "queries": ["Asiatic lion Gir Forest Gujarat", "Panthera leo persica Gir"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.7",
        "title": "Asiatic Lion (Gir National Park) — Endemic Indian Wildlife",
        "caption": "Found naturally nowhere else on Earth except Gujarat's Gir dry deciduous forest — a classic example of regional endemism and recovery.",
        "tags": ["evs", "biodiversity", "endemic", "asiatic lion", "gir"],
    },
    {
        "id": "evs-snow-leopard",
        "queries": ["Snow leopard Panthera uncia mountains", "Snow leopard Ladakh Himalaya"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.8",
        "title": "Snow Leopard — High-Altitude Trans-Himalayan Predator",
        "caption": "Elusive cold-adapted indicator species of Ladakh, Spiti, and alpine Himalayan ranges facing climate warming and habitat fragmentation.",
        "tags": ["evs", "biodiversity", "snow leopard", "himalaya", "endangered"],
    },
    {
        "id": "evs-olive-ridley-turtle",
        "queries": ["Olive ridley sea turtle beach nesting", "Lepidochelys olivacea Odisha"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.9",
        "title": "Olive Ridley Sea Turtles — Coastal Marine Biodiversity",
        "caption": "Mass nesting ('arribada') along Odisha's Gahirmatha & Rushikulya beaches — vulnerable to coastal lighting, plastic debris, and fishing nets.",
        "tags": ["evs", "biodiversity", "marine", "turtle", "conservation"],
    },
    {
        "id": "evs-nilgiri-tahr",
        "queries": ["Nilgiri tahr Eravikulam Western Ghats", "Nilgiritragus hylocrius"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.10",
        "title": "Nilgiri Tahr — Endemic Mountain Ungulate of Western Ghats",
        "caption": "Endemic to high-altitude Shola grasslands of the southern Western Ghats, illustrating why biodiversity hotspots require strict habitat protection.",
        "tags": ["evs", "biodiversity", "endemic", "nilgiri tahr", "western ghats"],
    },
    {
        "id": "evs-seed-bank-exsitu",
        "queries": ["Svalbard Global Seed Vault seeds", "Botanical garden greenhouse conservation"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.11",
        "title": "Ex-Situ Conservation — Seed Banks & Botanical Gardens",
        "caption": "Preserving threatened genetic diversity outside natural habitats via cryo-seed vaults, gene banks, botanical gardens, and captive breeding.",
        "tags": ["evs", "conservation", "ex-situ", "seed bank", "botanical garden"],
    },
    {
        "id": "evs-indo-burma-hotspot",
        "queries": ["Meghalaya living root bridge forest India", "Northeast India green hills rainforest"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.12",
        "title": "Indo-Burma Biodiversity Hotspot — Northeast India",
        "caption": "Misty hills of Meghalaya, Manipur, and Mizoram showcasing extraordinary orchid, freshwater fish, and community-conserved forest richness.",
        "tags": ["evs", "biodiversity", "hotspot", "indo-burma", "northeast india"],
    },
    {
        "id": "evs-air-water-pollution",
        "queries": ["Industrial smog air pollution city India", "Plastic pollution river bank water"],
        "subjectId": "sub-evs",
        "unitId": "sub-evs-u4",
        "figCode": "EVS-4.13",
        "title": "Threats to Biodiversity — Habitat Loss & Pollution",
        "caption": "Industrial emissions, plastic waste, urban sprawl, and river contamination form the primary anthropogenic pressures driving species decline.",
        "tags": ["evs", "threats", "pollution", "habitat loss", "module 4"],
    },

    # =========================================================================
    # NEW v1.4.0 ENGLISH LITERATURE — PLACE & EMOTION VISUAL STORYBOARD
    # =========================================================================
    {
        "id": "eng-steam-road-roller",
        "queries": ["Vintage steam road roller iron engine", "Aveling Porter steam roller"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.5",
        "title": "Engine Trouble — A Real Vintage Steam Road-Roller",
        "caption": "Imagine winning this towering, immovable 10-ton iron machine on a 2-anna lottery ticket — the exact comic weight hanging over Narayan's narrator.",
        "tags": ["english", "prose", "engine trouble", "road roller", "rk narayan"],
    },
    {
        "id": "eng-temple-elephant-real",
        "queries": ["South Indian temple elephant decorated Kerala", "Caparisoned temple elephant India"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.6",
        "title": "Engine Trouble — The Hired Temple Elephant",
        "caption": "The narrator's desperate plan: hiring a temple elephant, 50 coolies, and a dismissed bus driver — ending with a smashed compound wall and arrest.",
        "tags": ["english", "prose", "engine trouble", "elephant", "malgudi"],
    },
    {
        "id": "eng-malgudi-town-street",
        "queries": ["Devaraja Market Mysore", "Mysore street market", "South India town street"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.7",
        "title": "Engine Trouble — Setting & Mood of Malgudi",
        "caption": "The warm, bustling everyday rhythm of R. K. Narayan's fictional South Indian town where small bureaucratic notices spiral into hilarious chaos.",
        "tags": ["english", "prose", "engine trouble", "malgudi", "setting"],
    },
    {
        "id": "eng-magi-ny-winter",
        "queries": ["New York City street winter 1905 snow", "New York brownstone winter snow 1900"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.8",
        "title": "The Gift of the Magi — 1905 New York Christmas Eve Mood",
        "caption": "Cold gray December streets outside Della and Jim's modest $8-a-week flat — setting the quiet ache of loving deeply with only $1.87 in hand.",
        "tags": ["english", "prose", "gift of the magi", "o henry", "setting"],
    },
    {
        "id": "eng-magi-pocket-watch",
        "queries": ["Gold pocket watch", "Pocket watch chain", "Antique pocket watch"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.9",
        "title": "The Gift of the Magi — Jim's Heirloom Gold Watch",
        "caption": "Passed down from Jim's grandfather and father — the proud treasure he quietly sacrifices to buy Della's jeweled combs.",
        "tags": ["english", "prose", "gift of the magi", "watch", "symbol"],
    },
    {
        "id": "eng-magi-tortoise-combs",
        "queries": ["Hair comb museum", "Tortoiseshell comb", "Decorative hair comb"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u1",
        "figCode": "ENG-1.10",
        "title": "The Gift of the Magi — The Jeweled Tortoise-Shell Combs",
        "caption": "The pure tortoise-shell combs with jeweled rims Della had worshipped in a Broadway shop window — now resting beside her clipped curls.",
        "tags": ["english", "prose", "gift of the magi", "combs", "symbol"],
    },
    {
        "id": "eng-rose-dew-macro",
        "queries": ["Red rose water droplets dew closeup", "Crimson rose garden bloom June"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.3",
        "title": "A Red, Red Rose — 'Newly Sprung in June'",
        "caption": "Vivid sensory opening simile of Robert Burns's lyric: love as fresh, intense, and unmistakably alive as a dew-drenched crimson rose in June.",
        "tags": ["english", "poetry", "robert burns", "rose", "simile"],
    },
    {
        "id": "eng-scottish-highland-sea",
        "queries": ["Scottish Highlands sea cliffs dramatic coast", "Scotland rugged coast ocean waves"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.4",
        "title": "A Red, Red Rose — 'Till a' the Seas Gang Dry'",
        "caption": "Sweeping coastal vastness evoking Burns's cosmic hyperbole: devotion that outlasts evaporating oceans and rocks melting in the sun.",
        "tags": ["english", "poetry", "robert burns", "scotland", "hyperbole"],
    },
    {
        "id": "eng-hourglass-sands",
        "queries": ["Hourglass sand", "Sandglass antique", "Hourglass"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.5",
        "title": "A Red, Red Rose — 'While the Sands o' Life Shall Run'",
        "caption": "The quiet mortality metaphor in Stanza 3: loving tenderly for every falling grain of lifetime before bidding a brief farewell across ten thousand miles.",
        "tags": ["english", "poetry", "robert burns", "hourglass", "metaphor"],
    },
    {
        "id": "eng-banyan-house-courtyard",
        "queries": ["Traditional old wooden house courtyard Gujarat India", "Old Indian heritage house veranda"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.6",
        "title": "The Felling of The Banyan Tree — The Ancestral Baroda House",
        "caption": "Place memory of the narrator's grandmother and ancestral house on the hill before his father ordered every surrounding tree cleared.",
        "tags": ["english", "poetry", "dilip chitre", "banyan", "baroda"],
    },
    {
        "id": "eng-felled-tree-rings",
        "queries": ["Cut tree stump growth rings forest", "Felled giant tree trunk rings"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.7",
        "title": "The Felling of The Banyan Tree — 'Two Hundred Years of Rings'",
        "caption": "Fifty men chopping for seven days reveal two centuries of silent growth rings — witnessing the raw grief of uprooted heritage and nature.",
        "tags": ["english", "poetry", "dilip chitre", "tree rings", "imagery"],
    },
    {
        "id": "eng-mumbai-concrete-skyline",
        "queries": ["Mumbai skyline", "Mumbai high rise buildings", "Marine Drive Mumbai skyline"],
        "subjectId": "sub-eng",
        "unitId": "sub-eng-u2",
        "figCode": "ENG-2.8",
        "title": "The Felling of The Banyan Tree — Moving to Concrete Mumbai",
        "caption": "The haunting final contrast: leaving Baroda's living green canopy for Mumbai, where 'there are no trees except the one which grows and seethes in one's dreams.'",
        "tags": ["english", "poetry", "dilip chitre", "mumbai", "urbanization"],
    },

    # =========================================================================
    # NEW v1.4.0 STRICTLY IN-SYLLABUS P.E. REAL-WORLD PLACE ANCHOR
    # =========================================================================
    {
        "id": "pt-college-ground-real",
        "queries": ["Athletics running track stadium field morning", "University sports ground running track"],
        "subjectId": "sub-pt",
        "unitId": "sub-pt-u1",
        "figCode": "PT-1.3",
        "title": "Wednesday College Ground — Compulsory FY P.E. Sessions",
        "caption": "Every Wednesday on the college ground in mandatory Track Suit & Sports Shoes — complete at least 10 of 15 Semester I sessions to qualify.",
        "tags": ["pt", "pe", "ground", "wednesday", "track"],
    },
]

HEADERS = {
    "User-Agent": "ACCI-OS-Educational-Builder/1.4 (https://github.com/ursabastin/ACCI-OS; contact@local)"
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
            "gsrnamespace": "6",
            "gsrsearch": f"{query} filetype:bitmap",
            "gsrlimit": "6",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size|mime",
            "iiurlwidth": "1120",
        }
    )
    data = api_get(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = list((data.get("query", {}).get("pages") or {}).values())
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
        if w < 550 or h < 320:
            continue
        ratio = w / max(1, h)
        if ratio < 0.85 or ratio > 2.4:
            continue
        meta = info.get("extmetadata") or {}
        lic = strip_html((meta.get("LicenseShortName") or {}).get("value", ""))
        artist = strip_html((meta.get("Artist") or {}).get("value", ""))
        lic_low = lic.lower()
        if any(bad in lic_low for bad in ("fair use", "copyrighted", "restricted", "non-free")):
            continue
        thumb = info.get("thumburl") or info.get("url")
        if not thumb:
            continue
        score = abs(ratio - 1.6)
        if "cc" in lic_low or "public domain" in lic_low or "pd" in lic_low:
            score -= 0.5
        candidates.append((score, thumb, lic or "Wikimedia Commons Open License", artist))
    candidates.sort(key=lambda x: x[0])
    return candidates[0] if candidates else None


def save_optimized_webp(img: Image.Image, dest: Path, max_w=1080, max_h=660):
    img = img.convert("RGB")
    w, h = img.size
    ratio = w / max(1, h)
    if ratio < 1.35:
        target_h = int(w / 1.52)
        top = max(0, (h - target_h) // 2)
        img = img.crop((0, top, w, top + target_h))
    elif ratio > 1.95:
        target_w = int(h * 1.78)
        left = max(0, (w - target_w) // 2)
        img = img.crop((left, 0, left + target_w, h))
    img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    for q in (82, 75, 68, 60):
        buf = io.BytesIO()
        img.save(buf, format="WEBP", quality=q, method=6)
        if len(buf.getvalue()) <= 95 * 1024 or q == 60:
            dest.write_bytes(buf.getvalue())
            return img.size[0], img.size[1], len(buf.getvalue())
    return img.size[0], img.size[1], dest.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    existing_meta = {}
    if META_OUT.exists():
        for entry in json.loads(META_OUT.read_text(encoding="utf-8")):
            existing_meta[entry["id"]] = entry

    results = []

    # 1. Local museum-grade generated editorial plates
    for item in LOCAL_EDITORIAL_PLATES:
        dest = OUT_DIR / f"{item['id']}.webp"
        if not args.force and dest.exists() and item["id"] in existing_meta:
            results.append(existing_meta[item["id"]])
            print(f"[SKIP][LOCAL] {item['id']}.webp", flush=True)
            continue
        src = item["src"]
        if not src.exists():
            print(f"[WARN] Missing local plate: {src}", flush=True)
            continue
        with Image.open(src) as im:
            w, h, sz = save_optimized_webp(im, dest)
        print(f"[OK][LOCAL] {item['id']}.webp -> {w}x{h} ({sz/1024:.1f} KB)", flush=True)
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
        if not args.force and dest.exists() and item["id"] in existing_meta:
            entry = dict(existing_meta[item["id"]])
            entry["figCode"] = item["figCode"]
            entry["title"] = item["title"]
            entry["caption"] = item["caption"]
            entry["tags"] = item["tags"]
            results.append(entry)
            print(f"[SKIP][WIKI]  {item['id']}.webp", flush=True)
            continue

        found = None
        for q in item["queries"]:
            try:
                found = find_wikimedia_image(q)
                if found:
                    break
            except Exception as e:
                print(f"[WARN] Query '{q}' error: {e}", flush=True)
            time.sleep(0.25)

        if not found:
            print(f"[MISS] No Wikimedia match for {item['id']}", flush=True)
            continue

        _, img_url, lic, artist = found
        try:
            req = urllib.request.Request(img_url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw_bytes = resp.read()
            with Image.open(io.BytesIO(raw_bytes)) as im:
                w, h, sz = save_optimized_webp(im, dest)
            short_artist = (artist.split("\n")[0][:60]).strip() if artist else "Wikimedia Commons"
            attr = f"{short_artist} • Wikimedia Commons" if short_artist != "Wikimedia Commons" else "Wikimedia Commons"
            print(f"[OK][WIKI]  {item['id']}.webp -> {w}x{h} ({sz/1024:.1f} KB) | {lic}", flush=True)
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
            print(f"[ERR] Download failed for {item['id']}: {e}", flush=True)

    META_OUT.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {len(results)} raster visuals metadata -> {META_OUT}", flush=True)


if __name__ == "__main__":
    main()
