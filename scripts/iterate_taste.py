#!/usr/bin/env python3
"""
设计品味迭代脚本
从 feedback/inbox.jsonl 或指定文件读取用户反馈，使用 AI 更新 taste/profile.yaml
"""

import os
import sys
import json
import argparse
import yaml
from pathlib import Path
from datetime import datetime

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
FEEDBACK_INBOX = PROJECT_ROOT / "feedback/inbox.jsonl"
FEEDBACK_ARCHIVE = PROJECT_ROOT / "feedback/archive"


def load_taste_profile():
    """加载设计品味档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def save_taste_profile(profile):
    """保存设计品味档案"""
    with open(TASTE_PROFILE, 'w', encoding='utf-8') as f:
        yaml.dump(profile, f, allow_unicode=True, sort_keys=False)


def load_feedback_from_file(file_path):
    """从指定文件加载反馈"""
    feedbacks = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                feedbacks.append(json.loads(line))
    return feedbacks


def load_feedback():
    """加载反馈队列"""
    if not FEEDBACK_INBOX.exists():
        return []
    return load_feedback_from_file(FEEDBACK_INBOX)


def archive_feedback(feedbacks):
    """归档已处理的反馈"""
    FEEDBACK_ARCHIVE.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_file = FEEDBACK_ARCHIVE / f"feedback_{timestamp}.jsonl"

    with open(archive_file, 'w', encoding='utf-8') as f:
        for fb in feedbacks:
            f.write(json.dumps(fb, ensure_ascii=False) + '\n')

    # 清空 inbox
    if FEEDBACK_INBOX.exists():
        FEEDBACK_INBOX.unlink()
    print(f"✅ 已归档 {len(feedbacks)} 条反馈到: {archive_file}")


def analyze_feedback_with_ai(feedbacks, current_profile):
    """
    使用 AI 分析反馈并更新品味档案
    这里是一个规则引擎版本，实际可以接入 LLM
    """
    profile = current_profile.copy()

    if not feedbacks:
        return profile

    print(f"\n🤖 分析 {len(feedbacks)} 条反馈...")

    for fb in feedbacks:
        print(f"\n📋 作品: {fb.get('itemTitle')}")
        print(f"   评分: {fb.get('rating')}/10")
        print(f"   评价: {fb.get('text', '(无)')}")

        rating = fb.get('rating', 5)
        category = fb.get('category', 'unknown')

        # 根据评分调整权重
        if rating >= 8:
            print(f"   → 👍 高分作品，提升相关原则权重")
            # 高分作品：提升信息密度和功能主义权重
            for principle in profile.get('design_principles', []):
                if '信息密度' in principle.get('name', ''):
                    principle['weight'] = min(1.0, principle.get('weight', 0.5) + 0.1)
                if '功能主义' in principle.get('name', ''):
                    principle['weight'] = min(1.0, principle.get('weight', 0.5) + 0.1)

        elif rating <= 4:
            print(f"   → 👎 低分作品，降低相关原则权重")
            # 低分作品：可能需要调整
            for principle in profile.get('design_principles', []):
                if '微妙' in principle.get('name', ''):
                    principle['weight'] = max(0.1, principle.get('weight', 0.5) - 0.05)

        # 记录用户喜欢的类别
        if 'preferred_categories' not in profile:
            profile['preferred_categories'] = {}

        if rating >= 7:
            profile['preferred_categories'][category] = profile['preferred_categories'].get(category, 0) + 1

    # 添加反馈摘要
    profile['last_updated'] = datetime.now().isoformat()
    profile['feedback_count'] = profile.get('feedback_count', 0) + len(feedbacks)

    return profile


def main():
    parser = argparse.ArgumentParser(description='迭代设计品味档案')
    parser.add_argument('--file', '-f', help='从指定文件加载反馈 (JSONL)')
    args = parser.parse_args()

    print("=" * 60)
    print("Design Taste - 审美迭代工具")
    print("=" * 60)

    # 加载当前品味
    profile = load_taste_profile()
    print(f"\n📊 当前设计品味档案已加载")
    print(f"   - 设计原则: {len(profile.get('design_principles', []))} 条")
    print(f"   - 累计反馈: {profile.get('feedback_count', 0)} 条")

    # 加载反馈
    if args.file:
        feedback_file = Path(args.file).expanduser()
        if not feedback_file.exists():
            print(f"\n❌ 文件不存在: {feedback_file}")
            return
        feedbacks = load_feedback_from_file(feedback_file)
        print(f"\n📥 从文件加载 {len(feedbacks)} 条反馈: {feedback_file}")
    else:
        feedbacks = load_feedback()
        if not feedbacks:
            print("\n❌ 没有待处理的反馈")
            print("\n💡 使用方法:")
            print("   1. 在网站上提交评价")
            print("   2. 点击'下载反馈文件'")
            print("   3. 运行: python3 scripts/iterate_taste.py --file ~/Downloads/feedback.jsonl")
            return
        print(f"\n📥 找到 {len(feedbacks)} 条待处理反馈")

    # AI 分析并更新
    updated_profile = analyze_feedback_with_ai(feedbacks, profile)

    # 保存更新后的品味
    save_taste_profile(updated_profile)
    print("\n✅ 设计品味档案已更新!")

    # 归档反馈
    if not args.file:
        archive_feedback(feedbacks)

    print("\n🎉 迭代完成!")
    print("\n下一步:")
    print("   运行 python3 scripts/generate_image.py 生成新设计")


if __name__ == "__main__":
    main()
