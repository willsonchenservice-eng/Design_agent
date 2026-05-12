#!/usr/bin/env python3
"""
Import DESIGN.md files from awesome-design-md
Extract design tokens and integrate into our system
"""

import os
import sys
import json
import yaml
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
AWESOME_DIR = PROJECT_ROOT / "awesome-design-md" / "design-md"
TASTE_DIR = PROJECT_ROOT / "taste"
DESIGNS_DIR = PROJECT_ROOT / "designs"


def extract_design_tokens(design_md_path):
    """Extract tokens from a DESIGN.md file"""
    with open(design_md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    tokens = {
        "name": design_md_path.parent.name,
        "colors": {},
        "typography": {},
        "spacing": {},
        "radius": {},
        "principles": []
    }

    # Extract colors
    color_pattern = r'\*\*(.*?)\*\*\s*\((`#[a-fA-F0-9]{6}`|`rgba\([^)]+\)`|`#[a-fA-F0-9]{3}`)'
    for match in re.finditer(color_pattern, content):
        name = match.group(1).strip()
        color = match.group(2).strip('`')
        tokens["colors"][name] = color

    # Extract radius
    radius_pattern = r'(\d+)px|(\d+)–(\d+)px'
    for match in re.finditer(radius_pattern, content):
        if match.group(1):
            tokens["radius"][match.group(1) + "px"] = True
        elif match.group(2) and match.group(3):
            tokens["radius"][match.group(2) + "–" + match.group(3) + "px"] = True

    # Extract typography
    if "Inter" in content:
        tokens["typography"]["primary"] = "Inter"
    if "SF Pro" in content:
        tokens["typography"]["primary"] = "SF Pro"

    # Extract principles
    principles_section = re.search(r'## \d+\. Visual Theme & Atmosphere(.*?)(?=## \d+\.|$)', content, re.DOTALL)
    if principles_section:
        principles_text = principles_section.group(1)
        sentences = re.split(r'(?<=[.!?])\s+', principles_text)
        tokens["principles"] = [s.strip() for s in sentences[:5] if len(s.strip()) > 20]

    return tokens


def import_all_designs():
    """Import all designs from awesome-design-md"""
    DESIGNS_DIR.mkdir(exist_ok=True)

    designs = {}

    if not AWESOME_DIR.exists():
        print(f"awesome-design-md not found at {AWESOME_DIR}")
        print("Please run: git clone https://github.com/VoltAgent/awesome-design-md.git")
        return designs

    for design_dir in AWESOME_DIR.iterdir():
        if design_dir.is_dir():
            design_md = design_dir / "DESIGN.md"
            if design_md.exists():
                try:
                    tokens = extract_design_tokens(design_md)
                    designs[tokens["name"]] = tokens
                    print(f"✓ Imported {tokens['name']}")
                except Exception as e:
                    print(f"✗ Failed to import {design_dir.name}: {e}")

    # Save all designs
    with open(DESIGNS_DIR / "all_designs.json", 'w', encoding='utf-8') as f:
        json.dump(designs, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Imported {len(designs)} designs to {DESIGNS_DIR / 'all_designs.json'}")
    return designs


def create_mixed_design(design_names, output_name="mixed_design"):
    """Mix multiple designs into one"""
    all_designs_path = DESIGNS_DIR / "all_designs.json"
    if not all_designs_path.exists():
        print("Please run import first")
        return

    with open(all_designs_path, 'r', encoding='utf-8') as f:
        all_designs = json.load(f)

    mixed = {
        "name": output_name,
        "colors": {},
        "typography": {},
        "spacing": {},
        "radius": {},
        "principles": [],
        "sources": design_names
    }

    # Mix colors from first design
    if design_names and design_names[0] in all_designs:
        mixed["colors"] = all_designs[design_names[0]].get("colors", {})

    # Mix principles from all designs
    for name in design_names:
        if name in all_designs:
            mixed["principles"].extend(all_designs[name].get("principles", []))

    return mixed


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "import":
        import_all_designs()
    else:
        print("Usage:")
        print("  python import_design_md.py import  - Import all designs")
