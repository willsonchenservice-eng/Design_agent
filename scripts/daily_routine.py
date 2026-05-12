#!/usr/bin/env python3
"""
设计师日常 - 一键完成
分析灵感 → 整理反思 → 更新网站 → 写工作记录
"""

import os
import sys
import subprocess
from pathlib import Path

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent


def run_script(script_name, args=None):
    """运行脚本"""
    script_path = PROJECT_ROOT / "scripts" / script_name
    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args)

    print(f"\n{'=' * 60}")
    print(f"▶  {script_name}")
    print(f"{'=' * 60}")

    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    return result.returncode == 0


def main():
    print("=" * 60)
    print("✨ 设计师日常")
    print("=" * 60)
    print("\n今天做这些:")
    print("  1. 看看新收集的灵感")
    print("  2. 整理一下最近的喜好")
    print("  3. 更新网站")
    print("  4. 写篇工作记录")

    # 1. 分析灵感
    print("\n" + "=" * 60)
    print("▶  分析新收集的灵感...")
    print("=" * 60)
    if not run_script("visual_analyze.py"):
        print("\n分析灵感时有点小问题，不过继续~")

    # 2. 整理反思
    if not run_script("reflect_on_inspiration.py"):
        print("\n整理反思时有点小问题，不过继续~")

    # 3. 更新网站
    print("\n" + "=" * 60)
    print("▶  更新网站...")
    print("=" * 60)
    if not run_script("update_website.py"):
        print("\n更新网站时有点小问题，不过继续~")

    # 4. 写工作记录
    print("\n" + "=" * 60)
    print("▶  写篇工作记录...")
    print("=" * 60)
    if not run_script("write_journal.py"):
        print("\n今天没灵感写东西，没关系~")

    print("\n" + "=" * 60)
    print("🎉 今天的日常完成了!")
    print("=" * 60)
    print("\n✨ 刷新 http://localhost:8000 看看更新后的样子~")


if __name__ == "__main__":
    main()
