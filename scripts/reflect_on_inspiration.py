#!/usr/bin/env python3
"""
整理灵感与反思
基于最近收集和分析的灵感，更新自己的设计档案
"""
import os
import sys
import json
import yaml
from pathlib import Path
from datetime import datetime

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
ANALYSIS_DIR = PROJECT_ROOT / "analysis"


def load_profile():
    """加载设计档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def save_profile(profile):
    """保存设计档案"""
    with open(TASTE_PROFILE, 'w', encoding='utf-8') as f:
        yaml.dump(profile, f, allow_unicode=True, sort_keys=False)


def load_analyses():
    """加载最近的灵感分析"""
    analyses = []
    if not ANALYSIS_DIR.exists():
        return analyses

    for json_file in ANALYSIS_DIR.glob("*.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'analysis' in data:
                    analyses.append(data)
        except Exception as e:
            pass

    return analyses


def reflect_on_taste(profile, analyses):
    """反思并更新自己的设计倾向"""
    if not analyses:
        print("还没有分析过灵感，先去收集一些吧~")
        return profile

    print(f"\n📝 基于 {len(analyses)} 张灵感图，整理一下最近的喜好...")

    profile = profile.copy()

    # 收集风格统计
    style_counts = {}
    color_counts = {}

    for data in analyses:
        analysis = data.get('analysis', {})

        style = analysis.get('style', '')
        if style:
            style_counts[style] = style_counts.get(style, 0) + 1

        colors = analysis.get('colors', [])
        for color in colors:
            color_counts[color] = color_counts.get(color, 0) + 1

    # 更新自己的风格倾向
    if style_counts:
        sorted_styles = sorted(style_counts.keys(), key=lambda k: -style_counts[k])
        profile['preferred_styles'] = sorted_styles[:5]
        print(f"   最近常看的风格: {', '.join(profile['preferred_styles'])}")

    # 更新颜色偏好
    if color_counts:
        sorted_colors = sorted(color_counts.keys(), key=lambda k: -color_counts[k])
        profile['preferred_colors'] = sorted_colors[:8]
        print(f"   经常出现的颜色: {', '.join(profile['preferred_colors'][:5])}")

    # 更新整理记录次数 - 每次运行+1，而不是每次累加所有分析
    profile['journal_count'] = profile.get('journal_count', 0) + 1
    profile['last_reflected'] = datetime.now().isoformat()

    print(f"\n✅ 整理完成！这是第 {profile['journal_count']} 次整理灵感~")

    return profile


def main():
    print("=" * 60)
    print("📝 整理灵感与反思")
    print("=" * 60)

    profile = load_profile()
    analyses = load_analyses()

    if not analyses:
        print("\n还没有分析过的灵感")
        print("先运行: python scripts/visual_analyze.py 分析一些图片吧")
        return

    updated_profile = reflect_on_taste(profile, analyses)
    save_profile(updated_profile)

    print(f"\n档案已更新: {TASTE_PROFILE}")
    print("\n下一步可以:")
    print("  写一篇工作记录: python scripts/write_journal.py")
    print("  更新网站: python scripts/update_website.py")


if __name__ == "__main__":
    main()
