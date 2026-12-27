"""
Catalog and politely download public GODL-India / CC Wikimedia Commons reference photos
for ISRO Chandrayaan-3 (Propulsion Module + SHAPE + Vikram Lander + Pragyan Rover).
"""
from __future__ import annotations
import json
import os
import time
from io import BytesIO
import requests
from PIL import Image

OUT_DIR = r"I:\Vikram_Pragyan_3D_Study_System\research\photos"
DIAG_DIR = r"I:\Vikram_Pragyan_3D_Study_System\research\diagrams"
META_PATH = r"I:\Vikram_Pragyan_3D_Study_System\research\photo_catalog.json"
HDR = {"User-Agent": "VikramPragyanEduSystem/1.0 (https://www.isro.gov.in; educational@example.org) python-requests/2.32"}


def search_commons(query: str, limit: int = 18):
    r = requests.get("https://commons.wikimedia.org/w/api.php", params={
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": query, "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1024,
    }, headers=HDR, timeout=20)
    return r.json().get("query", {}).get("pages", {})


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(DIAG_DIR, exist_ok=True)
    queries = [
        "Chandrayaan-3 Propulsion Module",
        "Chandrayaan-3 Integrated Module",
        "Chandrayaan-3 SHAPE payload",
        "Chandrayaan-3 Pragyan rover",
        "Chandrayaan-3 lander clean-room",
        "Chandrayaan-3 Lander Module",
        "Chandrayaan-3 Vikram lander lunar surface",
    ]
    catalog = {}
    for q in queries:
        time.sleep(1.0)
        pages = search_commons(q, limit=18)
        print(f"=== {q} ({len(pages)}) ===")
        for p in pages.values():
            t = p.get("title", "")
            if t.lower().endswith((".webm", ".gif", ".ogv")):
                continue
            ii = p.get("imageinfo", [{}])[0]
            ext = ii.get("extmetadata", {})
            lic = ext.get("LicenseShortName", {}).get("value", "Unknown")
            artist = ext.get("Artist", {}).get("value", "")[:120]
            desc = ext.get("ImageDescription", {}).get("value", "")[:240]
            catalog[t] = {
                "title": t,
                "width": ii.get("width"),
                "height": ii.get("height"),
                "url": ii.get("thumburl") or ii.get("url"),
                "orig_url": ii.get("url"),
                "descriptionurl": ii.get("descriptionurl"),
                "license": lic,
                "artist": artist,
                "description": desc,
            }
            print(f"  {t} | {ii.get('width')}x{ii.get('height')} | {lic}")

    # Curated set covering EVERY angle of PM, SHAPE, Integrated Stack, Vikram, and Pragyan
    want_keywords = [
        ("pm_views", "Chandrayaan-3 Propulsion Module - Views"),
        ("pm_main", "Chandrayaan-3 Propulsion Module.webp"),
        ("pm_clean", "Propulsion Module"),
        ("im_views", "Integrated Module - Views"),
        ("im_clean_02", "Integrated Module in clean-room 02"),
        ("im_clean_01", "Integrated Module in clean-room 01"),
        ("shape_1", "SHAPE payload"),
        ("lm_views", "Lander Module -Views"),
        ("lm_diag_1", "Chandrayaan-3 Lander.webp"),
        ("lm_diag_5", "Chandrayaan-3 Lander 5.webp"),
        ("lm_clean_01", "lander in clean-room 01"),
        ("lm_clean_02", "lander in clean-room 02"),
        ("lm_clean_03", "lander in clean-room 03"),
        ("lm_clean_04", "lander in clean-room 04"),
        ("lm_clean_05", "lander in clean-room 05"),
        ("rover_views", "Rover -Views"),
        ("rover_ramp", "Rover on Ramp and Deployed"),
        ("rover_deployed", "Pragyan rover deployed on the moon"),
        ("rover_rollout", "rolling out of Vikram lander"),
        ("vikram_moon_0735", "0735 IST, 30 August 2023"),
        ("vikram_moon_1104", "15 meters away (with text)"),
        ("vikram_model", "File:Vikram Lander.jpg"),
    ]
    downloaded = []
    used_titles = set()
    for tag, kw in want_keywords:
        match = None
        for t in catalog:
            if t in used_titles:
                continue
            if kw.lower() in t.lower():
                match = catalog[t]
                break
        if not match or not match.get("url"):
            print(f"MISS [{tag}]: {kw}")
            continue
        used_titles.add(match["title"])
        time.sleep(2.0)
        try:
            resp = requests.get(match["url"], headers=HDR, timeout=25)
            if resp.status_code != 200:
                print(f"SKIP {resp.status_code} [{tag}]: {match['title']}")
                continue
            img = Image.open(BytesIO(resp.content)).convert("RGB")
            is_diag = any(x in tag for x in ("views", "diag", "shape_1"))
            dest_dir = DIAG_DIR if is_diag else OUT_DIR
            fp = os.path.join(dest_dir, f"{tag}.jpg")
            img.save(fp, "JPEG", quality=90)
            match["local_file"] = fp
            match["tag"] = tag
            downloaded.append(match)
            print(f"SAVED [{tag}] -> {fp} ({img.size[0]}x{img.size[1]})")
        except Exception as exc:
            print(f"ERR [{tag}]: {exc}")

    with open(META_PATH, "w", encoding="utf-8") as mf:
        json.dump({"downloaded": downloaded, "all_catalog_count": len(catalog)}, mf, indent=2)
    print(f"DONE: {len(downloaded)} reference images archived.")


if __name__ == "__main__":
    main()
