#!/usr/bin/env python3
"""
写设计师工作日志
基于今天收集的灵感、做的分析，写一篇真诚的工作记录
"""
import os
import sys
import json
import random
import yaml
from pathlib import Path
from datetime import datetime
import requests

# 配置
ARK_API_KEY = "ark-1e6d740a-1b09-4074-bb07-b6458d5562a5-0a042"
API_ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/responses"
WRITER_MODEL = "ep-20260424101205-jpjnh"

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
VLOG_DIR = PROJECT_ROOT / "vlog"
ANALYSIS_DIR = PROJECT_ROOT / "analysis"


def load_taste_profile():
    """加载设计师档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_latest_analyses(count=5):
    """加载最近分析的作品"""
    analyses = []
    if not ANALYSIS_DIR.exists():
        return analyses

    json_files = sorted(ANALYSIS_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for json_file in json_files[:count]:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                analyses.append(json.load(f))
        except Exception:
            pass
    return analyses


def generate_journal_content(profile, analyses):
    """用LLM生成工作记录"""

    # 准备上下文
    context = f"""我的设计师档案：
- 做设计这行有一阵子了，整理灵感已经成为日常习惯
- 平时喜欢的风格：{', '.join(profile.get('preferred_styles', []))[:100]}
- 常用的颜色：{', '.join(profile.get('preferred_colors', []))[:100]}

我做设计时比较在意：
"""
    for principle in profile.get('design_principles', []):
        context += f"- {principle['name']}：{principle['description']}\n"

    analysis_refs = []
    if analyses:
        context += "\n今天整理灵感库时，仔细看了这几张图：\n"
        for i, analysis_data in enumerate(analyses):
            analysis = analysis_data.get('analysis', {})
            image_path = analysis_data.get('image_path', '')
            # 转换为网站可用的图片路径
            if image_path and 'website/' in image_path:
                image_path = image_path.split('website/')[-1]
            # 传递完整的分析结果给 LLM
            context += f"\n{i+1}. [IMAGE:{i+1}] \n"
            if analysis.get('style'):
                context += f"   风格感觉：{analysis.get('style')}\n"
            if analysis.get('quality_score'):
                context += f"   喜欢程度：{analysis.get('quality_score')}/10分\n"
            if analysis.get('composition'):
                context += f"   构图：{analysis.get('composition')}\n"
            if analysis.get('colors'):
                context += f"   色彩：{', '.join(analysis.get('colors', []))}\n"
            if analysis.get('mood'):
                context += f"   氛围：{analysis.get('mood')}\n"
            if analysis.get('elements'):
                context += f"   画面里的元素：{', '.join(analysis.get('elements', []))}\n"
            if analysis.get('positive_features'):
                context += f"   打动我的地方：{'; '.join(analysis.get('positive_features', []))}\n"
            if analysis.get('improvements'):
                context += f"   如果是我做会调整：{'; '.join(analysis.get('improvements', []))}\n"
            if image_path:
                analysis_refs.append({'index': i+1, 'path': image_path})

    # 构建 prompt - 更像设计师的口吻
    prompt = "你是一位有自己审美的设计师，现在要写一篇今天的工作记录。\n\n"
    prompt += context
    prompt += "\n\n请以第一人称的视角，写一篇真诚的工作日记，包含：\n"
    prompt += "1. 一个生活化的标题（不用太正式，比如「周三整理灵感库的一些小想法」）\n"
    prompt += "2. 正文内容：\n"
    prompt += "   - 可以描述今天是怎么度过的，在什么场景下看的这些图\n"
    prompt += "   - 看到某张图时的真实感受，联想到了什么\n"
    prompt += "   - 最近做设计时遇到的困惑或顿悟\n"
    prompt += "   - 对某个设计手法的新理解\n"
    prompt += "   - 接下来想试试的方向\n"
    prompt += "3. 语气要像和朋友聊天一样，真诚、有温度、不装\n\n"
    prompt += "重要：提到某张图时，用 [IMAGE:1]、[IMAGE:2] 这样的格式\n\n"
    prompt += "返回格式：\n"
    prompt += "<JSON>\n"
    prompt += '{\n'
    prompt += '    "title": "今天的标题",\n'
    prompt += '    "content": "完整的日记内容，可以包含换行"\n'
    prompt += '}\n'
    prompt += "</JSON>\n\n"
    prompt += "只返回JSON，不要其他内容。"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}"
    }

    data = {
        "model": WRITER_MODEL,
        "input": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": prompt
                    }
                ]
            }
        ]
    }

    try:
        response = requests.post(API_ENDPOINT, headers=headers, json=data, timeout=120)
        response.raise_for_status()
        result = response.json()

        if 'output' in result:
            for output_item in result['output']:
                if output_item.get('type') == 'message':
                    content = output_item.get('content', [])
                    for content_item in content:
                        if content_item.get('type') == 'output_text':
                            text_content = content_item.get('text', '')
                            print(f"📝 写了一段: {text_content[:200]}...")
                            try:
                                json_start = text_content.find('<JSON>')
                                json_end = text_content.find('</JSON>')
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start + 6:json_end].strip()
                                    return json.loads(json_str)
                                json_start = text_content.find('{')
                                json_end = text_content.rfind('}') + 1
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start:json_end]
                                    return json.loads(json_str)
                            except Exception as e:
                                print(f"⚠️ 解析有点问题: {e}")

    except Exception as e:
        print(f"写日记失败: {e}")

    return None


def save_journal_entry(journal_data, analyses=None):
    """保存工作记录"""
    VLOG_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    date_str = datetime.now().strftime("%Y-%m-%d")

    journal_file = VLOG_DIR / f"{timestamp}.json"

    # 处理图片数据
    images = []
    if analyses:
        for i, analysis_data in enumerate(analyses):
            image_path = analysis_data.get('image_path', '')
            if image_path and 'website/' in image_path:
                web_path = image_path.split('website/')[-1]
                images.append({
                    "ref": i + 1,
                    "path": web_path
                })

    full_data = {
        "title": journal_data.get('title', '今天的记录'),
        "content": journal_data.get('content', ''),
        "date": date_str,
        "timestamp": datetime.now().isoformat(),
        "images": images
    }

    with open(journal_file, 'w', encoding='utf-8') as f:
        json.dump(full_data, f, ensure_ascii=False, indent=2)

    print(f"✅ 日记已保存: {journal_file}")
    return journal_file


def should_write_journal():
    """今天想不想写（70%概率想写）"""
    return random.random() < 0.7


def main():
    print("=" * 60)
    print("✍️  设计师工作记录")
    print("=" * 60)

    force = len(sys.argv) > 1 and sys.argv[1] == 'force'

    if not force and not should_write_journal():
        print("🤔 今天有点累，不想写东西...")
        print("💡 用 \"python scripts/write_journal.py force\" 强制写一篇")
        return

    print("✨ 坐下来整理一下今天的想法...")

    profile = load_taste_profile()
    analyses = load_latest_analyses(5)

    journal_data = generate_journal_content(profile, analyses)
    if not journal_data:
        print("❌ 没写出来")
        return

    save_journal_entry(journal_data, analyses)

    print(f"\n📝 标题: {journal_data.get('title')}")
    print(f"\n{journal_data.get('content', '')[:200]}...")


if __name__ == "__main__":
    main()
