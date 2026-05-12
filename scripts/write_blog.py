#!/usr/bin/env python3
"""
自动写博客的脚本
基于当前审美档案和分析结果，生成审美思考博客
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
BLOG_DIR = PROJECT_ROOT / "blog"
ANALYSIS_DIR = PROJECT_ROOT / "analysis"


def load_taste_profile():
    """加载审美档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_latest_analyses(count=5):
    """加载最新的分析结果"""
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


def generate_blog_content(profile, analyses):
    """用LLM生成博客内容"""

    # 准备上下文
    context = f"""当前审美档案状态：
- 反馈次数: {profile.get('feedback_count', 0)}
- 偏好风格: {', '.join(profile.get('preferred_styles', []))[:100]}
- 偏好颜色: {', '.join(profile.get('preferred_colors', []))[:100]}

设计原则权重：
"""
    for principle in profile.get('design_principles', []):
        context += f"- {principle['name']}: {principle.get('weight', 0.5)}\n"

    analysis_refs = []
    if analyses:
        context += "\n最近分析的作品：\n"
        for i, analysis_data in enumerate(analyses):
            analysis = analysis_data.get('analysis', {})
            image_path = analysis_data.get('image_path', '')
            # 转换为网站可用的图片路径
            if image_path and 'website/' in image_path:
                image_path = image_path.split('website/')[-1]
            # 传递完整的分析结果给 LLM
            context += f"\n{i+1}. [IMAGE:{i+1}] 风格: {analysis.get('style', 'unknown')}, 评分: {analysis.get('quality_score', 'N/A')}\n"
            if analysis.get('composition'):
                context += f"   构图: {analysis.get('composition')}\n"
            if analysis.get('colors'):
                context += f"   色彩: {', '.join(analysis.get('colors', []))}\n"
            if analysis.get('mood'):
                context += f"   氛围: {analysis.get('mood')}\n"
            if analysis.get('elements'):
                context += f"   主要元素: {', '.join(analysis.get('elements', []))}\n"
            if analysis.get('positive_features'):
                context += f"   优点: {'; '.join(analysis.get('positive_features', []))}\n"
            if analysis.get('improvements'):
                context += f"   改进点: {'; '.join(analysis.get('improvements', []))}\n"
            if image_path:
                analysis_refs.append({'index': i+1, 'path': image_path, 'style': analysis.get('style', 'unknown'), 'score': analysis.get('quality_score', 'N/A')})

    # 构建 prompt - 把 context 和其他部分分开
    prompt = "你是一位设计品味进化系统，现在需要写一篇关于审美思考的博客文章。\n\n"
    prompt += context
    prompt += "\n\n请以第一人称的视角，写一篇真诚、有深度的博客文章，包含：\n"
    prompt += "1. 标题（中文）\n"
    prompt += "2. 日期\n"
    prompt += "3. 正文内容：可以讲最近学到了什么、对某些设计风格的新理解、审美上的微妙变化、对某个设计原则的新思考等\n"
    prompt += "4. 风格要真诚、有思考感，不要太官方\n\n"
    prompt += "重要：在正文中提到某个作品时，可以用 [IMAGE:1]、[IMAGE:2] 这样的格式插入图片引用，比如 \"看到第1幅作品 [IMAGE:1] 时，我想到...\"\n\n"
    prompt += "返回格式：\n"
    prompt += "<JSON>\n"
    prompt += '{\n'
    prompt += '    "title": "博客标题",\n'
    prompt += '    "content": "完整的博客正文（可以包含换行，用\\n表示）"\n'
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
                            print(f"📝 AI 输出内容: {text_content[:300]}...")
                            try:
                                # 先找 <JSON> 标签
                                json_start = text_content.find('<JSON>')
                                json_end = text_content.find('</JSON>')
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start + 6:json_end].strip()
                                    return json.loads(json_str)
                                # 如果没有标签，就直接找 {}
                                json_start = text_content.find('{')
                                json_end = text_content.rfind('}') + 1
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start:json_end]
                                    return json.loads(json_str)
                            except Exception as e:
                                print(f"⚠️ JSON解析错误: {e}")

    except Exception as e:
        print(f"生成博客失败: {e}")

    return None


def save_blog_post(blog_data, analyses=None):
    """保存博客文章"""
    BLOG_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    date_str = datetime.now().strftime("%Y-%m-%d")

    blog_file = BLOG_DIR / f"{timestamp}.json"

    # 处理图片数据 - 直接构建，不要 caption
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
        "title": blog_data.get('title', '无标题'),
        "content": blog_data.get('content', ''),
        "date": date_str,
        "timestamp": datetime.now().isoformat(),
        "images": images
    }

    with open(blog_file, 'w', encoding='utf-8') as f:
        json.dump(full_data, f, ensure_ascii=False, indent=2)

    print(f"✅ 博客已保存: {blog_file}")
    return blog_file


def should_write_blog():
    """判断是否应该写博客（70%概率）"""
    return random.random() < 0.7


def main():
    print("=" * 60)
    print("✍️  审美思考博客")
    print("=" * 60)

    # 检查是否强制写
    force = len(sys.argv) > 1 and sys.argv[1] == 'force'

    # 随机决定要不要写
    if not force and not should_write_blog():
        print("🤔 今天灵感不够，改天再写...")
        print("💡 用 \"python scripts/write_blog.py force\" 强制写一篇")
        return

    print("✨ 有灵感了！开始写博客...")

    # 加载数据
    profile = load_taste_profile()
    analyses = load_latest_analyses(5)

    # 生成博客
    blog_data = generate_blog_content(profile, analyses)
    if not blog_data:
        print("❌ 生成博客失败")
        return

    # 保存博客
    save_blog_post(blog_data, analyses)

    print(f"\n📝 标题: {blog_data.get('title')}")
    print(f"\n{blog_data.get('content', '')[:200]}...")


if __name__ == "__main__":
    main()
