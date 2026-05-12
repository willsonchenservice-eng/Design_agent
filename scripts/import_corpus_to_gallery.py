#!/usr/bin/env python3
"""
把 corpus/references/ 里的作品导入到网站画廊
"""

import os
import sys
import json
import yaml
import shutil
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
CORPUS_DIR = PROJECT_ROOT / "corpus/references"
WEBSITE_DIR = PROJECT_ROOT / "website"
IMAGES_DIR = WEBSITE_DIR / "images"
SCRIPT_JS = WEBSITE_DIR / "script.js"


def load_existing_gallery():
    """从 script.js 加载已有的画廊数据"""
    content = SCRIPT_JS.read_text()

    # 找到 galleryItems 数组开始
    start_match = re.search(r'const galleryItems = \[', content)
    if not start_match:
        print("❌ 无法从 script.js 读取画廊数据")
        return [], content, 0, 0

    start_idx = start_match.end() - 1

    # 找到匹配的结束括号
    bracket_count = 1
    end_idx = start_idx
    while bracket_count > 0 and end_idx < len(content):
        end_idx += 1
        if content[end_idx] == '[':
            bracket_count += 1
        elif content[end_idx] == ']':
            bracket_count -= 1

    # 提取并解析每个对象
    items_str = content[start_idx+1 : end_idx]

    # 用简单的方法提取每个对象
    items = []
    obj_start = -1
    bracket_count = 0

    for i, c in enumerate(items_str):
        if c == '{':
            if bracket_count == 0:
                obj_start = i
            bracket_count += 1
        elif c == '}':
            bracket_count -= 1
            if bracket_count == 0 and obj_start >= 0:
                obj_str = items_str[obj_start:i+1]
                # 提取 id
                id_match = re.search(r'id:\s*(\d+)', obj_str)
                if id_match:
                    items.append({'id': int(id_match.group(1))})
                obj_start = -1

    max_id = max([item['id'] for item in items]) if items else 0

    return items, content, start_idx, end_idx, max_id


def get_corpus_items():
    """从 corpus/references/ 获取所有作品"""
    corpus_items = []

    if not CORPUS_DIR.exists():
        return corpus_items

    for item_dir in sorted(CORPUS_DIR.iterdir()):
        if not item_dir.is_dir() or item_dir.name.startswith('.'):
            continue

        # 读取 meta.yaml
        meta_file = item_dir / "meta.yaml"
        if not meta_file.exists():
            continue

        try:
            with open(meta_file, 'r', encoding='utf-8') as meta_f:
                meta = yaml.safe_load(meta_f)

            # 找到图片文件
            img_files = list(item_dir.glob("screenshot.*"))
            if not img_files:
                continue

            img_file = img_files[0]
            corpus_items.append({
                'dir': item_dir,
                'meta': meta,
                'img_file': img_file,
                'title': meta.get('title', item_dir.name)
            })
        except Exception as e:
            print(f"⚠️  跳过 {item_dir.name}: {e}")

    return corpus_items


def import_to_gallery():
    """导入作品到画廊"""
    print("=" * 60)
    print("Corpus → Gallery 导入工具")
    print("=" * 60)

    # 加载已有画廊
    existing_items, content, start_idx, end_idx, max_id = load_existing_gallery()
    existing_ids = set(item['id'] for item in existing_items)
    print(f"\n📊 已有作品: {len(existing_items)} 个 (max_id: {max_id})")

    # 获取 corpus 作品
    corpus_items = get_corpus_items()
    print(f"📚 Corpus 作品: {len(corpus_items)} 个")

    # 读取同步状态，看看哪些已经同步过
    sync_state_file = CORPUS_DIR / ".sync-state.json"
    synced_ids = set()
    if sync_state_file.exists():
        try:
            with open(sync_state_file, 'r') as f:
                sync_state = json.load(f)
                # 我们需要记录哪些已经导入到画廊
                gallery_imported = sync_state.get('gallery_imported', [])
                print(f"🔄 已导入画廊: {len(gallery_imported)} 个")
        except:
            pass

    # 准备新作品
    new_gallery_items = []
    next_id = max_id + 1

    for item in corpus_items:  # 导入全部
        eagle_id = item['meta'].get('eagle_id')
        if eagle_id and str(eagle_id) in [str(x) for x in gallery_imported]:
            continue

        # 复制图片到 website/images/
        img_ext = item['img_file'].suffix
        new_img_name = f"corpus_{next_id:04d}{img_ext}"
        new_img_path = IMAGES_DIR / new_img_name

        try:
            shutil.copy2(item['img_file'], new_img_path)
        except Exception as e:
            print(f"⚠️  复制图片失败 {item['title']}: {e}")
            continue

        # 确定类别
        eagle_tags = item['meta'].get('eagle_tags', [])
        category = 'art'  # 默认 art
        if any('ui' in tag.lower() or 'interface' in tag.lower() for tag in eagle_tags):
            category = 'ui'
        elif any('logo' in tag.lower() or 'brand' in tag.lower() for tag in eagle_tags):
            category = 'logo'
        elif any('web' in tag.lower() or 'website' in tag.lower() for tag in eagle_tags):
            category = 'web'
        elif any('painting' in tag.lower() or '油画' in tag for tag in eagle_tags):
            category = 'art'

        source = item['meta'].get('source', 'Eagle')
        if not source or source == '':
            source = 'Eagle Collection'

        new_item = {
            'id': next_id,
            'category': category,
            'image': f"images/{new_img_name}",
            'source': source
        }
        new_gallery_items.append(new_item)

        # 记录已导入
        gallery_imported.append(str(eagle_id) if eagle_id else str(next_id))
        next_id += 1

        if next_id % 20 == 0:
            print(f"   ... 已处理 {next_id - max_id - 1} 个")

    if not new_gallery_items:
        print("\n✅ 没有新作品需要导入！")
        return

    print(f"\n✨ 准备导入 {len(new_gallery_items)} 个新作品")

    # 生成新的 galleryItems 数组
    new_items_str = ""
    for item in existing_items:
        # 需要重新生成原有项的字符串
        # 这里简化处理：我们保留原有内容，只追加新项
        pass

    # 生成新项的字符串
    new_items_js = []
    for item in new_gallery_items:
        item_js = f"    {{ id: {item['id']}, category: '{item['category']}', image: '{item['image']}', source: '{item['source']}' }}"
        new_items_js.append(item_js)

    # 插入到原数组中
    # 先获取原数组内容
    original_array_str = content[start_idx:end_idx+1]
    # 去掉最后一个 ]
    original_array_content = original_array_str.rstrip()[:-1].rstrip()
    # 如果有内容，加逗号
    if original_array_content and not original_array_content.endswith(','):
        original_array_content += ','
    # 拼接
    new_array_str = original_array_content + '\n' + ',\n'.join(new_items_js) + '\n]'

    # 替换内容
    new_content = content[:start_idx] + new_array_str + content[end_idx+1:]

    # 写入
    SCRIPT_JS.write_text(new_content)

    # 更新同步状态
    if sync_state_file.exists():
        try:
            with open(sync_state_file, 'r') as f:
                sync_state = json.load(f)
        except:
            sync_state = {}
    else:
        sync_state = {}

    sync_state['gallery_imported'] = gallery_imported
    with open(sync_state_file, 'w') as f:
        json.dump(sync_state, f)

    print(f"\n✅ 导入完成！")
    print(f"   新增作品: {len(new_gallery_items)} 个")
    print(f"   图库总数: {len(existing_items) + len(new_gallery_items)} 个")


if __name__ == "__main__":
    import_to_gallery()
