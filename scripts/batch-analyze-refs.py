#!/usr/bin/env python3
"""
批量分析参考作品，生成 notes.md 草稿
调用 Claude Code 来分析图片并生成初稿
"""

import os
import sys
import json
import yaml
from pathlib import Path
from datetime import datetime

CORPUS_REFERENCES_PATH = Path(__file__).parent.parent / "corpus/references"


def find_unannotated_refs():
    """找出还没有写 notes 的参考作品"""
    unannotated = []

    for ref_dir in sorted(CORPUS_REFERENCES_PATH.iterdir()):
        if not ref_dir.is_dir() or ref_dir.name.startswith("."):
            continue

        notes_file = ref_dir / "notes.md"
        meta_file = ref_dir / "meta.yaml"

        if not meta_file.exists():
            continue

        # 检查 notes 是否已填写
        if notes_file.exists():
            content = notes_file.read_text().strip()
            # 如果只有模板，算未填写
            if "## 为什么喜欢这个设计？" in content:
                lines = content.split("\n")
                # 检查是否有实际内容
                has_content = False
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith("#") and line != "-":
                        has_content = True
                        break
                if has_content:
                    continue

        unannotated.append(ref_dir)

    return unannotated


def generate_analysis_task(ref_dirs):
    """生成分析任务的 prompt"""
    task = f"""# 批量分析参考作品任务

## 目标
我有 {len(ref_dirs)} 个设计参考作品需要分析。请逐个查看并为每个作品生成 notes.md 草稿。

## 当前的设计品味
（读取 taste/profile.yaml）

## 待分析作品列表
"""

    for i, ref_dir in enumerate(ref_dirs, 1):
        meta_file = ref_dir / "meta.yaml"
        with open(meta_file, "r") as f:
            meta = yaml.safe_load(f)

        # 找图片文件
        image_files = list(ref_dir.glob("screenshot.*"))
        image_path = image_files[0] if image_files else None

        task += f"""
---

## 作品 {i}: {ref_dir.name}

**元数据**:
- 标题: {meta.get('title', 'N/A')}
- 来源: {meta.get('source_url', 'N/A')}
- 标签: {meta.get('tags', [])}
- 尺寸: {meta.get('dimensions', {})}

**图片路径**: {image_path}

**请分析**:
1. 这个设计有什么特点？
2. 它符合我们的设计品味吗？为什么？
3. 有哪些具体的设计细节值得借鉴？

请将结果写入: {ref_dir / 'notes.md'}
"""

    return task


def main():
    print("=" * 60)
    print("批量分析参考作品工具")
    print("=" * 60)

    refs = find_unannotated_refs()

    if not refs:
        print("\n✅ 所有参考作品都已有 notes！")
        return 0

    print(f"\n找到 {len(refs)} 个待分析的作品:\n")
    for ref in refs[:10]:
        print(f"  - {ref.name}")
    if len(refs) > 10:
        print(f"  ... 还有 {len(refs) - 10} 个")

    print("\n" + "=" * 60)
    print("接下来请让 Claude Code 执行以下任务:")
    print("=" * 60)
    print("\n请说:")
    print('\n  "请批量分析 corpus/references/ 下的参考作品，生成 notes.md 草稿"')
    print("\n或者复制下面的详细 prompt:\n")
    print(generate_analysis_task(refs[:5]))  # 只显示前5个作为示例
    print("\n" + "=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
