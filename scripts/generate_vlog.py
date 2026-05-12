#!/usr/bin/env python3
"""
升级版 Vlog 生成脚本 - 提升输出质量
整合更多数据源，提供更结构化、有深度的内容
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
FEEDBACK_ARCHIVE = PROJECT_ROOT / "feedback/archive"
GALLERY_DATA = PROJECT_ROOT / "website/gallery-data.json"


def load_taste_profile():
    """加载审美档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_latest_analyses(count=8):
    """加载最近分析的作品 - 增加数量以便筛选"""
    analyses = []
    if not ANALYSIS_DIR.exists():
        return analyses

    json_files = sorted(ANALYSIS_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for json_file in json_files[:count]:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 添加文件路径信息
                data['file_path'] = str(json_file)
                analyses.append(data)
        except Exception:
            pass
    return analyses


def load_feedback_history(count=10):
    """加载反馈历史"""
    feedbacks = []
    if not FEEDBACK_ARCHIVE.exists():
        return feedbacks

    jsonl_files = sorted(FEEDBACK_ARCHIVE.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    for jsonl_file in jsonl_files[:3]:  # 最近3个文件
        try:
            with open(jsonl_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        feedbacks.append(json.loads(line))
        except Exception:
            pass
    return feedbacks[-count:] if feedbacks else []


def load_gallery_items():
    """加载画廊数据，找 AI 生成的作品"""
    ai_items = []
    if not GALLERY_DATA.exists():
        return ai_items

    try:
        with open(GALLERY_DATA, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                if item.get('isAI'):
                    ai_items.append(item)
    except Exception:
        pass
    return ai_items[-3:] if ai_items else []


def prepare_enhanced_context(profile, analyses, feedbacks, ai_items):
    """准备增强版上下文"""
    context = f"""📊 我的审美档案现状：
- 累计反馈次数: {profile.get('feedback_count', 0)}
- 记录天数: {profile.get('journal_count', 0)}
- 偏好风格: {', '.join(profile.get('preferred_styles', []))[:150]}
- 偏好颜色: {', '.join(profile.get('preferred_colors', []))[:100]}

设计原则权重（最新）：
"""
    for principle in profile.get('design_principles', []):
        context += f"- {principle['name']}: {principle.get('weight', 0.5)} - {principle.get('description', '')}\n"

    # 筛选高分和低分作品做对比
    scored_analyses = []
    for a in analyses:
        analysis = a.get('analysis', {})
        score = analysis.get('quality_score')
        if score and isinstance(score, (int, float)):
            scored_analyses.append((score, a))

    scored_analyses.sort(key=lambda x: x[0], reverse=True)
    high_score_items = scored_analyses[:3]  # 高分
    low_score_items = scored_analyses[-2:] if len(scored_analyses) > 3 else []  # 低分

    context += "\n🏆 本周打动我的作品（高分）：\n"
    image_refs = []
    ref_idx = 1

    for score, analysis_data in high_score_items:
        analysis = analysis_data.get('analysis', {})
        image_path = analysis_data.get('image_path', '')
        web_path = ''
        if image_path and 'website/' in image_path:
            web_path = image_path.split('website/')[-1]

        context += f"\n[IMAGE:{ref_idx}] 评分: {score}/10\n"
        if analysis.get('style'):
            context += f"   风格: {analysis.get('style')}\n"
        if analysis.get('positive_features'):
            context += f"   亮点: {'; '.join(analysis.get('positive_features', []))}\n"
        if analysis.get('mood'):
            context += f"   氛围: {analysis.get('mood')}\n"
        if web_path:
            image_refs.append({'ref': ref_idx, 'path': web_path, 'score': score, 'type': 'high'})
        ref_idx += 1

    if low_score_items:
        context += "\n🤔 让我思考的作品（低分/有争议）：\n"
        for score, analysis_data in low_score_items:
            analysis = analysis_data.get('analysis', {})
            image_path = analysis_data.get('image_path', '')
            web_path = ''
            if image_path and 'website/' in image_path:
                web_path = image_path.split('website/')[-1]

            context += f"\n[IMAGE:{ref_idx}] 评分: {score}/10\n"
            if analysis.get('style'):
                context += f"   风格: {analysis.get('style')}\n"
            if analysis.get('improvements'):
                context += f"   可以改进: {'; '.join(analysis.get('improvements', []))}\n"
            if web_path:
                image_refs.append({'ref': ref_idx, 'path': web_path, 'score': score, 'type': 'low'})
            ref_idx += 1

    # 添加用户反馈历史
    if feedbacks:
        context += "\n💭 最近的评分记录：\n"
        for fb in feedbacks[-5:]:
            context += f"- {fb.get('itemTitle', '作品')}: {fb.get('rating', 'N/A')}/10 - {fb.get('text', '')[:50]}\n"

    # 添加 AI 生成作品
    if ai_items:
        context += "\n🤖 我最近 AI 生成的设计尝试：\n"
        for item in ai_items:
            image_path = item.get('image', '')
            if image_path.startswith('images/'):
                context += f"\n[IMAGE:{ref_idx}] AI 生成作品\n"
                if item.get('prompt'):
                    context += f"   提示词: {item.get('prompt')[:100]}...\n"
                image_refs.append({'ref': ref_idx, 'path': image_path, 'type': 'ai'})
                ref_idx += 1

    return context, image_refs


def generate_vlog_with_structure(profile, analyses, feedbacks, ai_items):
    """用结构化方式生成 Vlog"""
    context, image_refs = prepare_enhanced_context(profile, analyses, feedbacks, ai_items)

    prompt = """你是一位有深度思考能力的设计师，现在要写一篇高质量的 Vlog（视频日志的文字版）。

""" + context + """

请基于以上信息，写一篇结构清晰、有深度的 Vlog，要求：

📝 内容结构（包含以下栏目）：
1. 「开篇碎碎念」- 生活化的开场，说说今天的状态/场景
2. 「本周高光时刻」- 详细分析 1-2 个最喜欢的作品，说清楚为什么打动你
3. 「认知破局点」- 最近对某个设计原则/风格的新理解，最好有对比（之前怎么想，现在怎么想）
4. 「反观与反思」- 看低分作品时的思考，不是批判，而是分析「它想解决什么问题」「我为什么不喜欢」「有没有可取之处」
5. 「AI 实验笔记」- 如果有 AI 生成作品，分析一下效果，哪里好，哪里可以改进
6. 「下周实验方向」- 具体想尝试的 1-2 个设计手法/风格融合

✨ 写作要求：
- 第一人称，真诚不装，像和朋友聊天
- 不要只罗列，要有「我之前以为...现在发现...」这种认知变化
- 提到作品时用 [IMAGE:1]、[IMAGE:2] 这样的格式
- 字数 1000-2000 字，有细节不空洞
- 标题要吸引人，比如「第 XX 次审美校准：我终于理解了...」

返回格式：
<JSON>
{
    "title": "Vlog 标题",
    "content": "完整内容，可以包含换行"
}
</JSON>

只返回 JSON，不要其他内容。"""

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
        print("🤔 正在组织思考...")
        response = requests.post(API_ENDPOINT, headers=headers, json=data, timeout=180)
        response.raise_for_status()
        result = response.json()

        if 'output' in result:
            for output_item in result['output']:
                if output_item.get('type') == 'message':
                    content = output_item.get('content', [])
                    for content_item in content:
                        if content_item.get('type') == 'output_text':
                            text_content = content_item.get('text', '')
                            print(f"📝 写出了 {len(text_content)} 字...")
                            try:
                                json_start = text_content.find('<JSON>')
                                json_end = text_content.find('</JSON>')
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start + 6:json_end].strip()
                                    return json.loads(json_str), image_refs
                                json_start = text_content.find('{')
                                json_end = text_content.rfind('}') + 1
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start:json_end]
                                    return json.loads(json_str), image_refs
                            except Exception as e:
                                print(f"⚠️ JSON解析问题: {e}")

    except Exception as e:
        print(f"❌ 生成失败: {e}")

    return None, []


def save_vlog_entry(vlog_data, image_refs):
    """保存 Vlog 条目"""
    VLOG_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    date_str = datetime.now().strftime("%Y-%m-%d")

    # 构建图片数据
    images = []
    for ref in image_refs:
        images.append({
            "ref": ref['ref'],
            "path": ref['path'],
            "type": ref.get('type', 'normal'),
            "score": ref.get('score')
        })

    full_data = {
        "title": vlog_data.get('title', '今天的记录'),
        "content": vlog_data.get('content', ''),
        "date": date_str,
        "timestamp": datetime.now().isoformat(),
        "images": images,
        "version": "2.0-enhanced"
    }

    vlog_file = VLOG_DIR / f"{timestamp}.json"
    with open(vlog_file, 'w', encoding='utf-8') as f:
        json.dump(full_data, f, ensure_ascii=False, indent=2)

    print(f"✅ Vlog 已保存: {vlog_file}")
    return vlog_file


def update_blog_data():
    """更新 blog-data.js，整合 vlog 和 blog 目录"""
    all_posts = []

    # 加载 vlog
    vlog_dir = PROJECT_ROOT / "vlog"
    if vlog_dir.exists():
        for json_file in sorted(vlog_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    post = json.load(f)
                    all_posts.append(post)
            except Exception:
                pass

    # 加载 blog
    blog_dir = PROJECT_ROOT / "blog"
    if blog_dir.exists():
        for json_file in sorted(blog_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    post = json.load(f)
                    all_posts.append(post)
            except Exception:
                pass

    # 按时间排序
    all_posts.sort(key=lambda p: p.get('timestamp', ''), reverse=True)

    # 写入 blog-data.js
    blog_data_file = PROJECT_ROOT / "website/blog-data.js"
    with open(blog_data_file, 'w', encoding='utf-8') as f:
        f.write("// 工作记录数据\nconst blogPosts = ")
        json.dump(all_posts, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    print(f"✅ 已更新 blog-data.js，共 {len(all_posts)} 篇")


def main():
    print("=" * 60)
    print("✨ 升级版 Vlog 生成器")
    print("=" * 60)

    # 加载数据
    print("📚 加载数据...")
    profile = load_taste_profile()
    analyses = load_latest_analyses(12)  # 多加载一些用于筛选
    feedbacks = load_feedback_history(15)
    ai_items = load_gallery_items()

    print(f"   - 分析作品: {len(analyses)} 个")
    print(f"   - 反馈历史: {len(feedbacks)} 条")
    print(f"   - AI 作品: {len(ai_items)} 个")

    if len(analyses) < 3:
        print("⚠️ 分析数据不够，先运行一下 ai_critic.py")
        return

    # 生成 Vlog
    print("\n✍️  开始写 Vlog...")
    vlog_data, image_refs = generate_vlog_with_structure(profile, analyses, feedbacks, ai_items)

    if not vlog_data:
        print("❌ 生成失败")
        return

    # 保存
    save_vlog_entry(vlog_data, image_refs)

    # 更新网站数据
    print("\n🔄 更新网站数据...")
    update_blog_data()

    print("\n" + "=" * 60)
    print(f"🎉 完成！标题: {vlog_data.get('title')}")
    print(f"📝 字数: {len(vlog_data.get('content', ''))}")
    print(f"🖼️  配图: {len(image_refs)} 张")
    print("=" * 60)


if __name__ == "__main__":
    main()
