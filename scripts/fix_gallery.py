#!/usr/bin/env python3
"""
正确扫描并生成gallery数据，处理URL编码
"""
import json
import re
import urllib.parse
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
WEBSITE_DIR = PROJECT_ROOT / "website"
SCRIPT_JS = WEBSITE_DIR / "script.js"


def scan_images():
    """扫描所有图片，正确处理路径"""
    images_dir = WEBSITE_DIR / "images"
    images = []
    item_id = 1

    # 扫描所有图片文件
    extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
    for img_path in images_dir.rglob('*'):
        if img_path.suffix.lower() in extensions and img_path.is_file():
            # 构造相对路径，使用/分隔符，并对每个部分URL编码
            rel_path = img_path.relative_to(WEBSITE_DIR)

            # 对路径的每一部分进行URL编码
            encoded_parts = []
            for part in rel_path.parts:
                encoded_parts.append(urllib.parse.quote(part))
            rel_path_str = '/'.join(encoded_parts)

            # 分析分类
            path_str = str(rel_path).lower()
            category = 'ui'
            source = 'Collection'
            is_ai = False

            if 'dieter' in path_str or 'rams' in path_str or '设计师' in path_str:
                category = 'design'
                source = 'Dieter Rams'
            elif '油画' in path_str or 'art' in path_str:
                category = 'art'
                source = 'Oil Painting'
            elif 'black' in path_str or '黑神话' in path_str or 'wukong' in path_str or 'game' in path_str:
                category = 'game'
                source = 'Black Myth Wukong'
            elif 'wutiao' in path_str:
                category = 'ui'
                source = 'Wutiao'
            elif 'avantgarde' in path_str:
                category = 'ai'
                source = 'AI Generated'
                is_ai = True
            elif 'logo' in path_str:
                category = 'logo'
            elif 'web' in path_str:
                category = 'web'

            images.append({
                'id': item_id,
                'path': rel_path_str,
                'category': category,
                'source': source,
                'is_ai': is_ai
            })
            item_id += 1

    return images


def update_gallery():
    """更新 gallery 脚本"""
    script_content = SCRIPT_JS.read_text(encoding='utf-8')

    # 扫描新图片
    images = scan_images()
    print(f"扫描到 {len(images)} 张图片")

    # 生成新的 galleryItems
    new_items = []
    for img in images:
        item_str = f"    {{ id: {img['id']}, category: '{img['category']}', image: '{img['path']}', source: '{img['source']}'"
        if img['is_ai']:
            item_str += ", isAI: true"
        item_str += " }"
        new_items.append(item_str)

    new_array_str = "const galleryItems = [\n" + ",\n".join(new_items) + "\n];"

    # 替换
    new_script = re.sub(r'const galleryItems = \[[\s\S]*?\];', new_array_str, script_content)

    SCRIPT_JS.write_text(new_script, encoding='utf-8')
    print(f"✅ 已更新 gallery")


if __name__ == "__main__":
    update_gallery()
