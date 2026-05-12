#!/usr/bin/env python3
"""
一键审美进化 - 完全自动化
AI 评价 → 迭代审美 → 更新网站 → 生成新设计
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
    print(f"▶  运行: {script_name}")
    print(f"{'=' * 60}")

    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    return result.returncode == 0


def main():
    print("=" * 60)
    print("🎨 Design Taste - 一键审美进化")
    print("=" * 60)
    print("\n📋 自动化流程:")
    print("   1. AI 评论家评价作品库")
    print("   2. 根据评价迭代审美档案")
    print("   3. 自动更新网站展示新审美")
    print("   4. 使用新审美生成设计")

    # 1. AI 评价
    if not run_script("ai_critic.py"):
        print("\n❌ AI 评价失败")
        return

    # 2. 迭代审美
    if not run_script("iterate_taste.py"):
        print("\n❌ 审美迭代失败")
        return

    # 3. 更新网站
    print("\n" + "=" * 60)
    print("▶  更新网站...")
    print("=" * 60)
    if not run_script("update_website.py"):
        print("\n❌ 网站更新失败")
        return

    # 4. 生成新设计
    print("\n" + "=" * 60)
    print("▶  生成新设计...")
    print("=" * 60)
    if not run_script("generate_image.py"):
        print("\n❌ 生成失败")
        return

    print("\n" + "=" * 60)
    print("🎉 审美进化完成!")
    print("=" * 60)
    print("\n✨ 你的设计品味已经进化了一代!")
    print("🌐 刷新 http://localhost:8000 查看更新后的网站")
    print("📁 查看 generations/ 目录获取新生成的设计")


if __name__ == "__main__":
    main()
