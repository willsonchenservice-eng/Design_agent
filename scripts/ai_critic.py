#!/usr/bin/env python3
"""
AI 评论家 - 自动评价作品并生成反馈
根据当前的 taste/profile.yaml 对作品库进行评价
"""

import os
import sys
import json
import yaml
import random
import re
from pathlib import Path
from datetime import datetime

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
FEEDBACK_INBOX = PROJECT_ROOT / "feedback/inbox.jsonl"
WEBSITE_JS = PROJECT_ROOT / "website/script.js"


def load_gallery_items():
    """从 website/script.js 加载画廊数据"""
    content = WEBSITE_JS.read_text()

    # 找到 galleryItems 数组开始
    start_match = re.search(r'const galleryItems = \[', content)
    if not start_match:
        print("❌ 无法从 script.js 读取画廊数据")
        return []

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
                # 解析这个对象
                try:
                    item = parse_js_object(obj_str)
                    if item:
                        items.append(item)
                except:
                    pass
                obj_start = -1

    if items:
        print(f"✅ 从 website/script.js 加载了 {len(items)} 个作品")
        return items

    print("❌ 解析画廊数据失败")
    return []


def parse_js_object(obj_str):
    """简单解析 JavaScript 对象"""
    item = {}
    # 提取 id
    id_match = re.search(r'id:\s*(\d+)', obj_str)
    if id_match:
        item['id'] = int(id_match.group(1))
    # 提取 category
    cat_match = re.search(r"category:\s*'([^']+)'", obj_str)
    if cat_match:
        item['category'] = cat_match.group(1)
    # 提取 source
    source_match = re.search(r"source:\s*'([^']+)'", obj_str)
    if source_match:
        item['source'] = source_match.group(1)
    # 检查 isAI
    if 'isAI:' in obj_str:
        item['isAI'] = True
    # 生成默认 title
    item['title'] = item.get('source', 'Work') + ' #' + str(item.get('id', 0))
    return item if 'id' in item else None


# 作品数据（从网站动态加载）
GALLERY_ITEMS = load_gallery_items()


def load_taste_profile():
    """加载设计品味档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def calculate_score(item, profile):
    """根据品味计算作品得分"""
    base_score = 5

    # 提取设计原则权重
    principles = profile.get('design_principles', [])
    info_density_weight = next(
        (p.get('weight', 0.5) for p in principles if '信息密度' in p.get('name', '')),
        0.5
    )
    functionalism_weight = next(
        (p.get('weight', 0.5) for p in principles if '功能主义' in p.get('name', '')),
        0.5
    )
    subtlety_weight = next(
        (p.get('weight', 0.5) for p in principles if '微妙' in p.get('name', '')),
        0.5
    )

    # 根据类别调整分数
    category = item.get('category', '')
    if category == 'ui':
        # UI 作品：信息密度和功能主义影响大
        base_score += info_density_weight * 2
        base_score += functionalism_weight * 2
    elif category == 'logo':
        # Logo：微妙的层次感影响大
        base_score += subtlety_weight * 3
    elif category == 'web':
        # 网页：综合考虑
        base_score += info_density_weight * 1.5
        base_score += functionalism_weight * 1.5
    elif category == 'ai':
        # AI 生成的作品：给一点加分鼓励
        base_score += 1

    # 考虑用户历史偏好
    preferred_cats = profile.get('preferred_categories', {})
    if category in preferred_cats:
        base_score += preferred_cats[category] * 0.5

    # 加入随机性（让评价更真实）
    base_score += random.uniform(-1, 1)

    # 限制在 1-10 分
    return max(1, min(10, round(base_score)))


def generate_comment(item, score, profile):
    """生成评价文本"""
    comments_high = [
        "信息密度恰到好处，功能优先的设计理念体现得很好",
        "层次感处理得非常微妙，没有过度装饰",
        "简洁而不简单，很好地平衡了功能性和美观",
        "这个设计完全符合我的品味！",
        "暖灰色调的运用很成熟，圆角处理也很克制",
    ]

    comments_medium = [
        "整体不错，但信息密度还有提升空间",
        "层次感可以再微妙一些",
        "功能性和美观性的平衡还可以优化",
        "有一些值得借鉴的地方，但也有改进空间",
    ]

    comments_low = [
        "信息密度偏低，装饰性元素过多",
        "对比过于强烈，缺少微妙的层次感",
        "功能性考虑不足，形式大于内容",
        "圆角处理有点过度，可以更克制一些",
    ]

    if score >= 8:
        comment = random.choice(comments_high)
    elif score >= 5:
        comment = random.choice(comments_medium)
    else:
        comment = random.choice(comments_low)

    # 根据设计原则添加个性化评价
    principles = profile.get('design_principles', [])
    for p in principles:
        if random.random() < 0.3:
            comment += f" | {p.get('name', '')}: {p.get('description', '')[:30]}..."

    return comment


def ai_critique(profile, num_items=5):
    """AI 评价作品"""
    print(f"\n🤖 AI 评论家开始工作...")
    print(f"   评价标准:")
    for p in profile.get('design_principles', []):
        print(f"   - {p.get('name')} (权重: {p.get('weight', 0.5):.2f})")

    # 随机选择作品进行评价
    items_to_critique = random.sample(GALLERY_ITEMS, min(num_items, len(GALLERY_ITEMS)))

    feedbacks = []
    for item in items_to_critique:
        score = calculate_score(item, profile)
        comment = generate_comment(item, score, profile)

        feedback = {
            "rating": score,
            "text": comment,
            "itemId": item["id"],
            "itemTitle": item["title"],
            "category": item["category"],
            "source": "AI Critic",
            "timestamp": datetime.now().isoformat()
        }
        feedbacks.append(feedback)

        print(f"\n📋 作品: {item['title']}")
        print(f"   评分: {score}/10")
        print(f"   评价: {comment}")

    return feedbacks


def save_feedback(feedbacks):
    """保存反馈到 inbox"""
    FEEDBACK_INBOX.parent.mkdir(parents=True, exist_ok=True)

    with open(FEEDBACK_INBOX, 'a', encoding='utf-8') as f:
        for fb in feedbacks:
            f.write(json.dumps(fb, ensure_ascii=False) + '\n')

    print(f"\n✅ 已保存 {len(feedbacks)} 条 AI 评价到: {FEEDBACK_INBOX}")


def main():
    print("=" * 60)
    print("Design Taste - AI 评论家")
    print("=" * 60)

    profile = load_taste_profile()
    print(f"\n📊 当前设计品味档案已加载")
    print(f"   - 设计原则: {len(profile.get('design_principles', []))} 条")
    print(f"   - 累计反馈: {profile.get('feedback_count', 0)} 条")

    # AI 评价作品
    import sys
    num_items = 30
    if len(sys.argv) > 1:
        num_items = int(sys.argv[1])
    feedbacks = ai_critique(profile, num_items=num_items)

    # 保存反馈
    save_feedback(feedbacks)

    print(f"\n🎉 AI 评价完成!")
    print(f"\n下一步:")
    print(f"   运行 python3 scripts/iterate_taste.py 进行审美迭代")


if __name__ == "__main__":
    main()
