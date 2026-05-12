#!/usr/bin/env python3
"""
极简反馈工具
不用写 notes.md，只用简单的评分和标签
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

CORPUS_REFERENCES_PATH = Path(__file__).parent.parent / "corpus/references"
FEEDBACK_INBOX = Path(__file__).parent.parent / "feedback/inbox.jsonl"


def list_references():
    """列出所有参考作品"""
    refs = []
    for ref_dir in sorted(CORPUS_REFERENCES_PATH.iterdir()):
        if not ref_dir.is_dir() or ref_dir.name.startswith("."):
            continue
        refs.append(ref_dir)
    return refs


def add_feedback(ref_name, rating, tags=None, comment=""):
    """添加一条极简反馈"""
    feedback = {
        "id": f"quick-{int(datetime.now().timestamp())}",
        "timestamp": datetime.now().isoformat(),
        "type": "quick_feedback",
        "reference": ref_name,
        "rating": rating,
        "tags": tags or [],
        "comment": comment,
    }

    with open(FEEDBACK_INBOX, "a") as f:
        f.write(json.dumps(feedback, ensure_ascii=False) + "\n")

    print(f"✓ 已记录反馈: {ref_name} - {rating}/10")


def main():
    print("=" * 60)
    print("极简反馈工具")
    print("=" * 60)
    print()
    print("用法:")
    print("  1. 交互模式（推荐）: python scripts/quick-feedback.py")
    print("  2. 命令行模式: python scripts/quick-feedback.py <作品序号> <评分> [标签...]")
    print()
    print("示例:")
    print('  python scripts/quick-feedback.py 17 8 "信息密度高" "配色好"')
    print()

    if len(sys.argv) > 1:
        # 命令行模式
        ref_idx = int(sys.argv[1]) - 1
        rating = int(sys.argv[2])
        tags = sys.argv[3:] if len(sys.argv) > 3 else []

        refs = list_references()
        if ref_idx < 0 or ref_idx >= len(refs):
            print(f"错误: 作品序号必须在 1-{len(refs)} 之间")
            return 1

        add_feedback(refs[ref_idx].name, rating, tags)
        return 0

    # 交互模式
    refs = list_references()
    print(f"找到 {len(refs)} 个参考作品\n")

    for i, ref in enumerate(refs[-20:], max(1, len(refs) - 19)):
        print(f"  [{i:2d}] {ref.name}")

    if len(refs) > 20:
        print(f"\n  ... (还有 {len(refs) - 20} 个，只显示最近 20 个)")

    print()
    print("输入 'q' 退出，或输入作品序号来评分:")

    while True:
        try:
            line = input("> ").strip()
            if not line:
                continue
            if line.lower() in ("q", "quit", "exit"):
                break

            parts = line.split()
            ref_idx = int(parts[0]) - 1

            if ref_idx < 0 or ref_idx >= len(refs):
                print(f"请输入 1-{len(refs)} 之间的序号")
                continue

            ref = refs[ref_idx]
            print(f"\n作品: {ref.name}")
            rating = input("评分 (1-10): ").strip()
            rating = int(rating) if rating.isdigit() else 5
            tags = input("标签 (空格分隔，可选): ").strip()
            tags = [t.strip() for t in tags.split()] if tags else []
            comment = input("一句话评论 (可选): ").strip()

            add_feedback(ref.name, rating, tags, comment)
            print()

        except (EOFError, KeyboardInterrupt):
            break
        except Exception as e:
            print(f"错误: {e}")

    print("\n再见!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
