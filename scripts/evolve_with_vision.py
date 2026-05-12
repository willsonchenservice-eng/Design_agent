#!/usr/bin/env python3
"""
视觉驱动的审美进化
结合视觉模型分析图片，自动更新设计品味档案
"""
import os
import sys
import json
import random
import yaml
from pathlib import Path
from datetime import datetime

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
WEBSITE_DIR = PROJECT_ROOT / "website"
ANALYSIS_DIR = PROJECT_ROOT / "analysis"


def load_taste_profile():
    """加载设计品味档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def save_taste_profile(profile):
    """保存设计品味档案"""
    with open(TASTE_PROFILE, 'w', encoding='utf-8') as f:
        yaml.dump(profile, f, allow_unicode=True, sort_keys=False)


def load_analyses():
    """加载已有的图片分析结果"""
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
            print(f"⚠️  无法加载 {json_file}: {e}")

    return analyses


def update_profile_with_vision(profile, analyses):
    """根据视觉分析更新品味档案"""
    if not analyses:
        print("⚠️  没有分析结果可用")
        return profile

    print(f"\n🔬 正在基于 {len(analyses)} 个视觉分析更新审美...")

    profile = profile.copy()

    # 收集风格统计
    style_counts = {}
    color_counts = {}
    quality_scores = []

    for data in analyses:
        analysis = data.get('analysis', {})

        # 统计风格
        style = analysis.get('style', 'unknown')
        if style:
            style_counts[style] = style_counts.get(style, 0) + 1

        # 统计颜色
        colors = analysis.get('colors', [])
        for color in colors:
            color_counts[color] = color_counts.get(color, 0) + 1

        # 统计质量分数
        score = analysis.get('quality_score')
        if isinstance(score, (int, float)) and 1 <= score <= 10:
            quality_scores.append(score)

    print(f"\n📊 风格统计: {style_counts}")

    # 更新 preferred_styles
    profile['preferred_styles'] = sorted(style_counts.keys(), key=lambda k: -style_counts[k])[:5]

    # 更新 preferred_colors
    profile['preferred_colors'] = sorted(color_counts.keys(), key=lambda k: -color_counts[k])[:8]

    # 更新视觉tokens
    if 'visual_tokens' not in profile:
        profile['visual_tokens'] = {}

    # 基于分析结果更新设计原则权重
    for principle in profile.get('design_principles', []):
        name = principle.get('name', '')

        # 根据风格调整权重
        if '极简' in name or 'minimal' in str(style_counts):
            if 'minimalist' in style_counts:
                principle['weight'] = min(1.0, principle.get('weight', 0.5) + 0.05 * style_counts['minimalist'])

        if '信息密度' in name:
            # 如果有高质量评分，提升信息密度权重
            avg_score = sum(quality_scores) / len(quality_scores) if quality_scores else 5
            if avg_score >= 7:
                principle['weight'] = min(1.0, principle.get('weight', 0.5) + 0.1)

    # 更新反馈计数
    profile['feedback_count'] = profile.get('feedback_count', 0) + len(analyses)
    profile['last_updated'] = datetime.now().isoformat()

    print(f"✅ 审美已更新!")
    print(f"   - 偏好风格: {profile['preferred_styles']}")
    print(f"   - 偏好颜色: {profile['preferred_colors'][:5]}...")

    return profile


def main():
    print("=" * 60)
    print("🎨 视觉驱动的审美进化")
    print("=" * 60)

    # 1. 加载当前审美档案
    profile = load_taste_profile()
    print(f"✅ 加载当前审美档案")

    # 2. 加载视觉分析结果
    analyses = load_analyses()

    if not analyses:
        print("\n⚠️  没有找到视觉分析结果")
        print("   请先运行: python scripts/visual_analyze.py")
        print("   或者: python scripts/visual_analyze.py <图片路径>")
        return

    # 3. 更新审美
    updated_profile = update_profile_with_vision(profile, analyses)

    # 4. 保存
    save_taste_profile(updated_profile)
    print(f"\n✅ 审美档案已保存: {TASTE_PROFILE}")

    # 5. 提示下一步
    print(f"\n🚀 下一步:")
    print(f"   用新审美生成设计: python scripts/generate_image.py")


if __name__ == "__main__":
    main()
