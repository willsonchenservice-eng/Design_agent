#!/usr/bin/env python3
"""
Auto-update gallery with new wutiao images
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
WEBSITE_DIR = PROJECT_ROOT / "website"
IMAGES_DIR = WEBSITE_DIR / "images"

# Read current script.js
script_js = WEBSITE_DIR / "script.js"
content = script_js.read_text()

# Extract the galleryItems array
import re

# Find the galleryItems start
match = re.search(r'const galleryItems = \[', content)
if not match:
    print("❌ Could not find galleryItems")
    exit(1)

# Find where the array ends (find matching ])
start_idx = match.end() - 1
bracket_count = 1
end_idx = start_idx

while bracket_count > 0 and end_idx < len(content):
    end_idx += 1
    if content[end_idx] == '[':
        bracket_count += 1
    elif content[end_idx] == ']':
        bracket_count -= 1

# Extract current items
current_items_str = content[start_idx:end_idx+1]

# Find all wutiao images
wutiao_images = sorted([f for f in IMAGES_DIR.iterdir() if f.is_file() and f.name.startswith('wutiao_')])

# Generate new items
new_items = []
current_id = 100  # Start IDs high to avoid conflicts

for img in wutiao_images:
    new_items.append(f"""    {{
        id: {current_id},
        title: 'Wutiao Design {current_id - 99}',
        category: 'ui',
        image: 'images/{img.name}',
        source: 'Wutiao'
    }}""")
    current_id += 1

# Now, let's parse existing items and check which wutiao images are already there
existing_images = set(re.findall(r"'images/(wutiao_[^']+)'", current_items_str))

# Filter to only add new images
items_to_add = []
for img in wutiao_images:
    if img.name not in existing_images:
        items_to_add.append(img)

if not items_to_add:
    print("✅ No new wutiao images to add")
    exit(0)

print(f"📥 Adding {len(items_to_add)} new images to gallery")

# Create the new item strings
new_item_strings = []
for img in items_to_add:
    new_item_strings.append(f"""    {{
        id: {current_id},
        title: 'Wutiao Design {current_id - 99}',
        category: 'ui',
        image: 'images/{img.name}',
        source: 'Wutiao'
    }}""")
    current_id += 1

# Insert new items at the beginning of the galleryItems array
insert_pos = start_idx + 1  # After the [

new_content = content[:insert_pos] + "\n" + ",\n".join(new_item_strings) + "," + content[insert_pos:]

script_js.write_text(new_content)
print(f"✅ Updated {WEBSITE_DIR / 'script.js'}")
print(f"   Added {len(items_to_add)} new images")
