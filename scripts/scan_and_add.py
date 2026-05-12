#!/usr/bin/env python3
"""
扫描新素材并添加到画廊
"""
import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
WEBSITE_DIR = PROJECT_ROOT / "website"
SCRIPT_JS = WEBSITE_DIR / "script.js"


def scan_images():
    """扫描所有图片"""
    images_dir = WEBSITE_DIR / "images"
    images = []

    # 扫描所有图片文件
    extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
    for img_path in images_dir.rglob('*'):
        if img_path.suffix.lower() in extensions and img_path.is_file():
            # 构造相对路径
            rel_path = img_path.relative_to(WEBSITE_DIR)
            rel_path_str = str(rel_path).replace('\\', '/')

            # 分析分类
            path_str = str(rel_path).lower()
            category = 'ui'
            source = 'Collection'

            if 'dieter' in path_str or 'rams' in path_str:
                category = 'design'
                source = 'Dieter Rams'
            elif 'oil' in path_str or '油画' in path_str:
                category = 'art'
                source = 'Oil Painting'
            elif 'black' in path_str or '黑神话' in path_str or 'wukong' in path_str:
                category = 'game'
                source = 'Black Myth Wukong'
            elif 'wutiao' in path_str:
                category = 'ui'
                source = 'Wutiao'
            elif 'avantgarde' in path_str:
                category = 'ai'
                source = 'AI Generated'

            images.append({
                'path': rel_path_str,
                'category': category,
                'source': source
            })

    return images


def update_gallery():
    """更新 gallery 脚本"""
    script_content = SCRIPT_JS.read_text(encoding='utf-8')

    # 找到 galleryItems 数组部分
    match = re.search(r'(const galleryItems = \[)([\s\S]*?)(\];)', script_content)
    if not match:
        print("❌ 无法找到 galleryItems")
        return

    # 扫描新图片
    images = scan_images()

    # 生成新的 galleryItems
    new_items = []
    item_id = 2000
    for img in images:
        item_id += 1
        is_ai = img['category'] == 'ai'
        new_items.append(
            f"    {{ id: {item_id}, category: '{img['category']}', image: '{img['path']}', source: '{img['source']}'{', isAI: true' if is_ai else ''} }}"
        )

    # 替换
    new_array_str = 'const galleryItems = [\n' + ',\n'.join(new_items) + '\n];'
    new_script = re.sub(r'const galleryItems = \[[\s\S]*?\];', new_array_str, script_content)

    SCRIPT_JS.write_text(new_script, encoding='utf-8')
    print(f"✅ 已更新画廊，共 {len(images)} 张图片")


if __name__ == "__main__":
    update_gallery()
