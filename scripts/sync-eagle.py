#!/usr/bin/env python3
"""
Eagle 灵感库同步脚本
将 Eagle 库中的作品同步到 corpus/references/
优先读取 Eagle 中的 tags 和 annotation
"""

import os
import sys
import json
import shutil
from pathlib import Path
from datetime import datetime

# 配置
EAGLE_LIBRARY_PATH = Path("/Users/bytedance/Pictures/旺仔的灵感库.library")
CORPUS_REFERENCES_PATH = Path(__file__).parent.parent / "corpus/references"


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


def generate_notes_content(meta):
    """根据 Eagle 数据生成 notes.md 内容"""
    title = meta.get("title", "Untitled")
    eagle_tags = meta.get("eagle_tags", [])
    eagle_annotation = meta.get("eagle_annotation", "")
    rating = meta.get("_rating")

    lines = [f"# {title}", ""]

    if rating or eagle_tags or eagle_annotation:
        lines.append("## 📝 来自 Eagle")
        lines.append("")

        if rating:
            lines.append(f"**评分**: {rating}/10")
            lines.append("")

        if eagle_tags:
            lines.append("**标签**:")
            for tag in eagle_tags:
                lines.append(f"- {tag}")
            lines.append("")

        if eagle_annotation:
            lines.append("**注释**:")
            lines.append(eagle_annotation)
            lines.append("")

        lines.append("---")
        lines.append("")

    lines.append("## 🤖 AI 草稿分析")
    lines.append("")
    lines.append("*(运行 `请批量分析 corpus/references/ 下的参考作品` 来生成)*")
    lines.append("")
    lines.append("### 设计特点")
    lines.append("- ")
    lines.append("")
    lines.append("### 可借鉴的细节")
    lines.append("- ")

    return "\n".join(lines)


def sync_to_corpus(items: list[dict], corpus_path: Path):
    """将作品同步到 corpus/references/"""
    corpus_path.mkdir(parents=True, exist_ok=True)

    synced_count = 0
    skipped_count = 0

    # 加载同步状态记录
    state_file = corpus_path / ".sync-state.json"
    synced_ids = set()
    if state_file.exists():
        try:
            with open(state_file, "r") as f:
                state = json.load(f)
                synced_ids = set(state.get("synced_ids", []))
        except:
            pass

    # 获取已存在的目录，确定下一个序号
    existing_dirs = sorted([d for d in corpus_path.iterdir() if d.is_dir()])
    next_idx = len(existing_dirs) + 1

    for item in items:
        item_id = item["id"]

        if item_id in synced_ids:
            skipped_count += 1
            continue

        item_name = item.get("name", f"untitled-{item_id}")
        eagle_tags = item.get("tags", [])
        eagle_annotation = item.get("annotation", "")
        rating = parse_rating_from_tags(eagle_tags)

        safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in item_name)
        safe_name = safe_name[:50].rstrip()
        target_dir_name = f"{next_idx:03d}-{safe_name}"
        target_dir = corpus_path / target_dir_name

        if target_dir.exists():
            next_idx += 1
            continue

        target_dir.mkdir(parents=True)

        # 复制图片文件
        image_file = item.get("_image_file")
        if image_file:
            ext = image_file.suffix
            shutil.copy2(image_file, target_dir / f"screenshot{ext}")

        # 生成 meta.yaml
        import yaml

        meta = {
            "eagle_id": item_id,
            "title": item_name,
            "source_url": item.get("url", ""),
            "imported_at": datetime.now().isoformat(),
            "eagle_created_at": datetime.fromtimestamp(
                item.get("btime", 0) / 1000
            ).isoformat()
            if item.get("btime")
            else None,
            "eagle_tags": eagle_tags,
            "eagle_annotation": eagle_annotation,
            "rating": rating,
            "palettes": item.get("palettes", []),
            "dimensions": {
                "width": item.get("width"),
                "height": item.get("height"),
            },
        }

        with open(target_dir / "meta.yaml", "w") as f:
            yaml.dump(meta, f, allow_unicode=True, sort_keys=False)

        # 生成 notes.md，优先用 Eagle 数据
        notes_content = generate_notes_content({
            "title": item_name,
            "eagle_tags": eagle_tags,
            "eagle_annotation": eagle_annotation,
            "_rating": rating,
        })
        with open(target_dir / "notes.md", "w") as f:
            f.write(notes_content)

        synced_ids.add(item_id)
        next_idx += 1
        synced_count += 1

        log_msg = f"✓ 同步: {target_dir_name}"
        if rating:
            log_msg += f" (评分: {rating}/10)"
        if eagle_tags:
            log_msg += f" [{', '.join(eagle_tags[:3])}]"
        print(log_msg)

    # 更新同步状态
    with open(state_file, "w") as f:
        json.dump({"synced_ids": list(synced_ids)}, f)

    print(f"\n同步完成!")
    print(f"  - 新增: {synced_count}")
    print(f"  - 跳过（已存在）: {skipped_count}")


def main():
    print("=" * 60)
    print("Eagle 灵感库同步工具")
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

    sync_to_corpus(items, CORPUS_REFERENCES_PATH)

    return 0


if __name__ == "__main__":
    sys.exit(main())
