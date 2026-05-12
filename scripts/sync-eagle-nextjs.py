#!/usr/bin/env python3
"""
Eagle 灵感库同步脚本 - Next.js 版本
将 Eagle 库中的作品同步到 design-taste-app/public/images/
并更新 gallery.ts
"""

import os
import sys
import json
import shutil
from pathlib import Path
from datetime import datetime

# 配置
EAGLE_LIBRARY_PATH = Path("/Users/bytedance/Pictures/旺仔的灵感库.library")
NEXTJS_APP_PATH = Path(__file__).parent.parent / "design-taste-app"
PUBLIC_IMAGES_PATH = NEXTJS_APP_PATH / "public" / "images"
THUMBS_PATH = NEXTJS_APP_PATH / "public" / "images_thumbs"
GALLERY_TS_PATH = NEXTJS_APP_PATH / "src" / "data" / "gallery.ts"


def parse_rating_from_tags(tags):
    """从标签中解析评分，例如 'rating:8' 或 '⭐8'"""
    rating = None
    for tag in tags:
        tag_lower = tag.lower()
        if tag_lower.startswith("rating:"):
            try:
                rating = int(tag_lower.split(":")[1])
            except:
                pass
        elif tag.startswith("⭐"):
            try:
                rating = int(tag[1:])
            except:
                pass
        elif tag.isdigit() and len(tag) == 1:
            rating = int(tag)
    return rating


def determine_category(tags, folders):
    """根据标签和文件夹确定分类"""
    category = "ui"  # 默认分类

    # 检查标签
    for tag in tags:
        tag_lower = tag.lower()
        if tag_lower in ["art", "艺术", "绘画"]:
            category = "art"
        elif tag_lower in ["design", "设计"]:
            category = "design"
        elif tag_lower in ["ai", "生成"]:
            category = "ai"
        elif tag_lower in ["game", "游戏"]:
            category = "game"
        elif tag_lower in ["logo"]:
            category = "logo"
        elif tag_lower in ["web"]:
            category = "web"

    return category


def load_eagle_metadata(eagle_path: Path) -> list[dict]:
    """加载 Eagle 库中所有作品的元数据"""
    images_dir = eagle_path / "images"
    if not images_dir.exists():
        print(f"错误: 找不到 images 目录: {images_dir}")
        return []

    items = []
    for item_dir in images_dir.iterdir():
        if not item_dir.is_dir() or not item_dir.name.endswith(".info"):
            continue

        metadata_file = item_dir / "metadata.json"
        if not metadata_file.exists():
            continue

        try:
            with open(metadata_file, "r") as f:
                metadata = json.load(f)

            # 跳过已删除的项目
            if metadata.get("isDeleted"):
                continue

            # 找到实际的图片文件
            image_files = list(item_dir.glob("*"))
            image_file = None
            for f in image_files:
                if f.is_file() and f.suffix.lower() in [
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".gif",
                    ".webp",
                    ".mp4",
                ]:
                    if not f.name.endswith("_thumbnail.png"):
                        image_file = f
                        break

            if image_file:
                metadata["_image_file"] = image_file
                metadata["_item_dir"] = item_dir
                items.append(metadata)

        except Exception as e:
            print(f"警告: 无法读取 {metadata_file}: {e}")

    return items


def generate_thumbnail(image_path: Path, thumb_path: Path, max_size=400, quality=50):
    """生成缩略图"""
    from PIL import Image
    try:
        with Image.open(image_path) as img:
            # 计算缩放比例
            ratio = min(max_size / img.width, max_size / img.height)
            if ratio >= 1:
                # 原图已经很小了，直接复制
                shutil.copy2(image_path, thumb_path)
                return

            new_size = (int(img.width * ratio), int(img.height * ratio))

            # 调整大小
            img.thumbnail(new_size, Image.Resampling.LANCZOS)

            # 确保目录存在
            thumb_path.parent.mkdir(parents=True, exist_ok=True)

            # 根据扩展名选择保存格式
            ext = image_path.suffix.lower()
            if ext in [".jpg", ".jpeg"]:
                img.save(thumb_path, "JPEG", quality=quality, optimize=True)
            elif ext == ".png":
                img.save(thumb_path, "PNG", optimize=True)
            elif ext == ".webp":
                img.save(thumb_path, "WebP", quality=quality)
            else:
                # 其他格式默认保存为 JPEG
                thumb_path = thumb_path.with_suffix(".jpg")
                img.save(thumb_path, "JPEG", quality=quality, optimize=True)

        return True
    except Exception as e:
        print(f"✗ 缩略图生成失败 {image_path}: {e}")
        return False


def load_existing_gallery():
    """加载现有的 gallery.ts"""
    if not GALLERY_TS_PATH.exists():
        return []

    try:
        # 读取文件内容
        content = GALLERY_TS_PATH.read_text()

        # 简单解析已有的 id
        existing_ids = set()

        # 查找所有 id: xxx,
        import re
        pattern = r"\{ id: (\d+|\"[^\"]+\"|'[^']+')"
        matches = re.findall(pattern, content)
        for match in matches:
            # 去掉引号
            if match.startswith('"') or match.startswith("'"):
                match = match[1:-1]
            try:
                existing_ids.add(int(match))
            except:
                existing_ids.add(match)

        return existing_ids

    except Exception as e:
        print(f"警告: 无法解析现有 gallery.ts: {e}")
        return set()


def sync_to_nextjs(items: list[dict]):
    """将作品同步到 Next.js 应用"""
    PUBLIC_IMAGES_PATH.mkdir(parents=True, exist_ok=True)
    THUMBS_PATH.mkdir(parents=True, exist_ok=True)

    # 加载同步状态和现有画廊
    state_file = GALLERY_TS_PATH.parent / ".eagle-sync-state.json"
    synced_ids = set()
    if state_file.exists():
        try:
            with open(state_file, "r") as f:
                state = json.load(f)
                synced_ids = set(state.get("synced_ids", []))
        except:
            pass

    existing_ids = load_existing_gallery()
    next_id = 10000
    while next_id in existing_ids:
        next_id += 1

    new_items_ts = []
    synced_count = 0
    skipped_count = 0

    for item in items:
        item_id = item["id"]

        if item_id in synced_ids:
            skipped_count += 1
            continue

        item_name = item.get("name", f"untitled-{item_id}")
        eagle_tags = item.get("tags", [])
        rating = parse_rating_from_tags(eagle_tags)
        category = determine_category(eagle_tags, item.get("folders", []))

        # 复制图片文件
        image_file = item.get("_image_file")
        if not image_file:
            continue

        # 生成安全的文件名
        safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in item_name)
        safe_name = safe_name[:50].rstrip()
        ext = image_file.suffix
        filename = f"eagle-{item_id}{ext}"
        image_path = PUBLIC_IMAGES_PATH / filename

        if not image_path.exists():
            shutil.copy2(image_file, image_path)
            print(f"✓ 复制图片: {filename}")

            # 生成缩略图
            thumb_filename = filename
            thumb_path = THUMBS_PATH / thumb_filename
            generate_thumbnail(image_file, thumb_path)

        # 添加到新 items 列表
        new_item_ts = f'  {{ id: {next_id}, category: "{category}", image: "/images/{filename}", source: "Eagle" }},'
        new_items_ts.append(new_item_ts)

        synced_ids.add(item_id)
        existing_ids.add(next_id)
        next_id += 1
        synced_count += 1

        log_msg = f"✓ 同步: {filename} ({category})"
        if rating:
            log_msg += f" [评分: {rating}/10]"
        print(log_msg)

    if new_items_ts:
        # 更新 gallery.ts
        gallery_ts_content = GALLERY_TS_PATH.read_text()

        # 找到 rawItems 数组，在最后一个 ] 之前插入新项
        # 先查找 rawItems 定义
        raw_items_start = gallery_ts_content.find("const rawItems: Omit<GalleryItem, 'thumbnail'>[] = [")
        if raw_items_start == -1:
            print("错误: 找不到 rawItems 定义")
            return

        # 找到数组结束的位置
        # 从 raw_items_start 开始查找匹配的 ]
        count = 1
        pos = gallery_ts_content.find("[", raw_items_start) + 1
        while count > 0 and pos < len(gallery_ts_content):
            if gallery_ts_content[pos] == "[":
                count += 1
            elif gallery_ts_content[pos] == "]":
                count -= 1
            pos += 1

        if count == 0:
            # 在结束 ] 之前插入新项
            insert_pos = pos - 1
            new_content = (
                gallery_ts_content[:insert_pos]
                + "\n"
                + "\n".join(new_items_ts)
                + "\n"
                + gallery_ts_content[insert_pos:]
            )
            GALLERY_TS_PATH.write_text(new_content)
            print(f"\n✓ 已更新 {GALLERY_TS_PATH}")
        else:
            print("错误: 无法定位 rawItems 数组结束位置")

    # 更新同步状态
    with open(state_file, "w") as f:
        json.dump({"synced_ids": list(synced_ids), "last_sync": datetime.now().isoformat()}, f)

    print(f"\n同步完成!")
    print(f"  - 新增: {synced_count}")
    print(f"  - 跳过（已存在）: {skipped_count}")


def main():
    print("=" * 60)
    print("Eagle 灵感库同步工具 - Next.js 版本")
    print("=" * 60)

    if not EAGLE_LIBRARY_PATH.exists():
        print(f"错误: Eagle 库不存在: {EAGLE_LIBRARY_PATH}")
        return 1

    print(f"\n读取 Eagle 库: {EAGLE_LIBRARY_PATH}")
    items = load_eagle_metadata(EAGLE_LIBRARY_PATH)

    if not items:
        print("错误: 没有找到任何作品")
        return 1

    print(f"找到 {len(items)} 个作品\n")

    sync_to_nextjs(items)

    return 0


if __name__ == "__main__":
    sys.exit(main())
