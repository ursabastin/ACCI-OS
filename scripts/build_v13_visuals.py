"""Unified ACCI OS v1.3.0 Visuals Pipeline Builder & Verifier.
1. Exports all ~100 Warm-Editorial SVG diagrams from scripts/v13_visuals/*.py.
2. Rasterizes all SVGs to crisp retina WebP via scripts/rasterize_svgs.mjs (headless Chrome/Edge).
3. Combines them with the 18 curated Wikimedia/Editorial raster WebPs (scripts/visuals_src/raster/).
4. Copies all ~118 optimized WebPs into Desktop (apps/desktop/public/visuals/) and Mobile (apps/mobile/assets/visuals/).
5. Generates packages/core/src/seeds/visual_manifest.json and apps/mobile/src/assets/visualRegistry.ts.
6. Supports `--verify` to audit 100% referential integrity across sem1_fy.json, manifest, Desktop & Mobile.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

SVG_DIR = REPO_ROOT / "scripts" / "visuals_src" / "svg"
COMPILED_DIR = REPO_ROOT / "scripts" / "visuals_src" / "compiled_webp"
RASTER_DIR = REPO_ROOT / "scripts" / "visuals_src" / "raster"
RASTER_META = REPO_ROOT / "scripts" / "visuals_src" / "raster_meta.json"

DESKTOP_VISUALS = REPO_ROOT / "apps" / "desktop" / "public" / "visuals"
MOBILE_VISUALS = REPO_ROOT / "apps" / "mobile" / "assets" / "visuals"
MOBILE_REGISTRY = REPO_ROOT / "apps" / "mobile" / "src" / "assets" / "visualRegistry.ts"
MANIFEST_OUT = REPO_ROOT / "packages" / "core" / "src" / "seeds" / "visual_manifest.json"
SEM1_PACK = REPO_ROOT / "packages" / "core" / "src" / "seeds" / "sem1_fy.json"


def build_all():
    from scripts.v13_visuals.diagrams_c import get_c_diagrams
    from scripts.v13_visuals.diagrams_math import get_math_diagrams
    from scripts.v13_visuals.diagrams_elec_web import get_elec_web_diagrams
    from scripts.v13_visuals.diagrams_humanities_pt import get_humanities_pt_diagrams

    diagrams = (
        get_c_diagrams()
        + get_math_diagrams()
        + get_elec_web_diagrams()
        + get_humanities_pt_diagrams()
    )
    print(f"Loaded {len(diagrams)} SVG technical diagrams across all 8 subjects.")

    SVG_DIR.mkdir(parents=True, exist_ok=True)
    COMPILED_DIR.mkdir(parents=True, exist_ok=True)
    for old in SVG_DIR.glob("*.svg"):
        old.unlink()

    seen_ids = set()
    for d in diagrams:
        vid = d["id"]
        if vid in seen_ids:
            raise ValueError(f"Duplicate diagram ID: {vid}")
        seen_ids.add(vid)
        (SVG_DIR / f"{vid}.svg").write_text(d["svg"], encoding="utf-8")

    # Rasterize all SVGs to retina WebP in one fast Chrome/Edge pass
    res = subprocess.run(
        ["node", str(REPO_ROOT / "scripts" / "rasterize_svgs.mjs")],
        cwd=str(REPO_ROOT),
        check=True,
    )
    assert res.returncode == 0

    # Prepare clean output directories
    for out_dir in (DESKTOP_VISUALS, MOBILE_VISUALS):
        out_dir.mkdir(parents=True, exist_ok=True)
        for old in out_dir.glob("*.webp"):
            old.unlink()

    manifest = []

    # 1. Copy compiled SVG WebPs
    for d in diagrams:
        vid = d["id"]
        src_webp = COMPILED_DIR / f"{vid}.webp"
        if not src_webp.exists():
            raise FileNotFoundError(f"Missing rasterized WebP: {src_webp}")
        with Image.open(src_webp) as im:
            w, h = im.size
        shutil.copy2(src_webp, DESKTOP_VISUALS / f"{vid}.webp")
        shutil.copy2(src_webp, MOBILE_VISUALS / f"{vid}.webp")
        manifest.append(
            {
                "id": vid,
                "subjectId": d["subjectId"],
                "unitId": d.get("unitId"),
                "figCode": d["figCode"],
                "title": d["title"],
                "caption": d["caption"],
                "sourceType": d.get("sourceType", "diagram"),
                "license": d.get("license", "ACCI OS Original"),
                "attribution": d.get("attribution", "ACCI OS Diagram Studio"),
                "width": w,
                "height": h,
                "tags": d.get("tags", []),
            }
        )

    # 2. Merge curated Wikimedia & Editorial raster WebPs
    if RASTER_META.exists():
        rasters = json.loads(RASTER_META.read_text(encoding="utf-8"))
        for r in rasters:
            vid = r["id"]
            if vid in seen_ids:
                raise ValueError(f"Collision between SVG and raster ID: {vid}")
            seen_ids.add(vid)
            src_webp = RASTER_DIR / f"{vid}.webp"
            if not src_webp.exists():
                raise FileNotFoundError(f"Missing raster WebP: {src_webp}")
            shutil.copy2(src_webp, DESKTOP_VISUALS / f"{vid}.webp")
            shutil.copy2(src_webp, MOBILE_VISUALS / f"{vid}.webp")
            manifest.append(r)

    # Sort deterministically by subject order + figCode
    sub_order = {
        "sub-c": 1,
        "sub-web": 2,
        "sub-elec": 3,
        "sub-math": 4,
        "sub-eng": 5,
        "sub-evs": 6,
        "sub-iks": 7,
        "sub-pt": 8,
    }
    manifest.sort(key=lambda m: (sub_order.get(m["subjectId"], 99), m["figCode"], m["id"]))

    MANIFEST_OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Auto-generate Mobile static require() registry for Metro bundler
    MOBILE_REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    reg_lines = [
        "// Auto-generated by scripts/build_v13_visuals.py — DO NOT EDIT MANUALLY",
        "import type { ImageSourcePropType } from 'react-native';",
        "",
        "export const VISUAL_SOURCES: Record<string, ImageSourcePropType> = {",
    ]
    for item in manifest:
        vid = item["id"]
        reg_lines.append(f"  '{vid}': require('../../assets/visuals/{vid}.webp'),")
    reg_lines.append("};")
    reg_lines.append("")
    MOBILE_REGISTRY.write_text("\n".join(reg_lines), encoding="utf-8")

    total_bytes = sum(p.stat().st_size for p in DESKTOP_VISUALS.glob("*.webp"))
    print(f"\n[OK] Built {len(manifest)} total visuals ({total_bytes / (1024*1024):.2f} MB total WebP bundle)")
    by_sub = {}
    for m in manifest:
        by_sub[m["subjectId"]] = by_sub.get(m["subjectId"], 0) + 1
    for sid, cnt in sorted(by_sub.items(), key=lambda x: sub_order.get(x[0], 99)):
        print(f"  - {sid}: {cnt} visuals")


def verify_all():
    manifest = json.loads(MANIFEST_OUT.read_text(encoding="utf-8"))
    manifest_ids = {m["id"] for m in manifest}
    assert len(manifest) >= 100, f"Expected >= 100 visuals, got {len(manifest)}"

    # Check every manifest asset exists on both Desktop & Mobile + has license
    for m in manifest:
        vid = m["id"]
        d_file = DESKTOP_VISUALS / f"{vid}.webp"
        m_file = MOBILE_VISUALS / f"{vid}.webp"
        assert d_file.exists(), f"Missing desktop visual: {d_file}"
        assert m_file.exists(), f"Missing mobile visual: {m_file}"
        assert m.get("license"), f"Missing license for {vid}"
        assert d_file.stat().st_size < 300 * 1024, f"Oversized visual: {vid} ({d_file.stat().st_size}B)"

    # Check Mobile visualRegistry.ts parity
    reg_text = MOBILE_REGISTRY.read_text(encoding="utf-8")
    reg_ids = set(re.findall(r"'([^']+)':\s*require\(", reg_text))
    assert reg_ids == manifest_ids, f"Registry mismatch: diff={manifest_ids ^ reg_ids}"

    # Check every visual:// reference in sem1_fy.json (notes, labs, MCQs) resolves cleanly
    pack = json.loads(SEM1_PACK.read_text(encoding="utf-8"))
    referenced = set()
    for n in pack.get("notes", []):
        for vid in re.findall(r"visual://([a-zA-Z0-9_-]+)", n.get("markdownBody", "")):
            assert vid in manifest_ids, f"Broken visual:// in note {n['id']}: {vid}"
            referenced.add(vid)
    for lab in pack.get("labAssignments", []):
        for vid in lab.get("visualIds") or []:
            assert vid in manifest_ids, f"Broken visualId in lab {lab['id']}: {vid}"
            referenced.add(vid)
    for q in pack.get("mcqQuestions", []):
        vid = q.get("visualId")
        if vid:
            assert vid in manifest_ids, f"Broken visualId in MCQ {q['id']}: {vid}"
            referenced.add(vid)

    total_mb = sum(p.stat().st_size for p in DESKTOP_VISUALS.glob("*.webp")) / (1024 * 1024)
    print(
        f"[VERIFY OK] {len(manifest)} visuals in manifest | "
        f"{len(referenced)} referenced across notes/labs/MCQs | "
        f"0 broken links | {total_mb:.2f} MB bundle size"
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        verify_all()
    else:
        build_all()
