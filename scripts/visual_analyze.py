#!/usr/bin/env python3
"""
视觉模型分析 - 分析图片的设计特征
使用火山引擎 Responses API
"""
import os
import sys
import json
import base64
import requests
from pathlib import Path
from typing import Optional, Dict, Any

# 配置
ARK_API_KEY = "ark-1e6d740a-1b09-4074-bb07-b6458d5562a5-0a042"
API_ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/responses"
VISION_MODEL = "ep-20260424101205-jpjnh"

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
WEBSITE_DIR = PROJECT_ROOT / "website"
ANALYSIS_DIR = PROJECT_ROOT / "analysis"


def encode_image_to_base64(image_path: Path) -> str:
    """将图片编码为base64"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def analyze_image(image_path: Path) -> Optional[Dict[str, Any]]:
    """调用视觉模型分析图片"""
    print(f"🔍 正在分析图片: {image_path.name}")

    # 检查文件是否存在
    if not image_path.exists():
        print(f"❌ 文件不存在: {image_path}")
        return None

    # 编码图片
    base64_image = encode_image_to_base64(image_path)
    image_ext = image_path.suffix.lower()[1:]

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}"
    }

    # 构建提示词，提取设计相关特征
    prompt = """请分析这张设计作品，提取以下信息并以JSON格式返回：
{
    "style": "设计风格（如：minimalist, brutalist, modern, vintage, dark-fantasy等）",
    "colors": ["主要颜色1", "主要颜色2", "主要颜色3"],
    "composition": "构图特点",
    "typography": "字体排版特点",
    "mood": "整体氛围和感觉",
    "quality_score": 0-10分的质量评分,
    "elements": ["主要设计元素1", "主要设计元素2"],
    "positive_features": ["优点1", "优点2"],
    "improvements": ["可改进点1", "可改进点2"]
}

只返回JSON，不要其他文字。"""

    data = {
        "model": VISION_MODEL,
        "input": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_image",
                        "image_url": f"data:image/{image_ext};base64,{base64_image}"
                    },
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
        print(f"   状态码: {response.status_code}")
        response.raise_for_status()
        result = response.json()

        # 解析返回内容 - 找到类型为message的output
        if 'output' in result:
            for output_item in result['output']:
                if output_item.get('type') == 'message':
                    content = output_item.get('content', [])
                    for content_item in content:
                        if content_item.get('type') == 'output_text':
                            text_content = content_item.get('text', '')
                            # 尝试提取JSON
                            try:
                                # 清理内容，只保留JSON部分
                                json_start = text_content.find('{')
                                json_end = text_content.rfind('}') + 1
                                if json_start >= 0 and json_end > json_start:
                                    json_str = text_content[json_start:json_end]
                                    analysis = json.loads(json_str)
                                    print(f"✅ 分析完成: {analysis.get('style', 'unknown')} style, score: {analysis.get('quality_score', 'N/A')}")
                                    return analysis
                            except Exception as e:
                                print(f"⚠️  解析JSON失败: {e}")
                                print(f"   原始内容: {text_content[:200]}...")

        return None

    except Exception as e:
        print(f"❌ API 请求失败: {e}")
        return None


def analyze_and_save(image_path: Path) -> Optional[Path]:
    """分析图片并保存结果"""
    analysis = analyze_image(image_path)
    if not analysis:
        return None

    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    # 保存分析结果
    timestamp = image_path.stat().st_mtime
    safe_name = image_path.name.replace('/', '_').replace('\\', '_')
    output_path = ANALYSIS_DIR / f"{safe_name}.json"

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            "image_path": str(image_path.relative_to(PROJECT_ROOT)),
            "analysis": analysis,
            "method": "vision-api",
            "timestamp": timestamp
        }, f, ensure_ascii=False, indent=2)

    print(f"📁 分析结果已保存: {output_path}")
    return output_path


def sample_analysis(count: int = 5):
    """随机选择一些图片进行分析"""
    import random

    images_dir = WEBSITE_DIR / "images"
    all_images = []

    # 收集所有图片
    for ext in ['*.jpg', '*.jpeg', '*.png', '*.webp', '*.gif']:
        all_images.extend(images_dir.rglob(ext))

    # 随机选择
    selected = random.sample(all_images, min(count, len(all_images)))

    print(f"🎯 开始分析 {len(selected)} 张图片...\n")

    results = []
    for img_path in selected:
        result = analyze_and_save(img_path)
        if result:
            results.append(result)
        print()

    print(f"✅ 完成分析 {len(results)} 张图片!")
    return results


def main():
    print("=" * 60)
    print("🎨 设计作品视觉分析 (Vision API模式)")
    print("=" * 60)

    # 如果有传入参数，分析指定图片
    if len(sys.argv) > 1:
        img_path = Path(sys.argv[1])
        if img_path.exists():
            analyze_and_save(img_path)
        else:
            print(f"❌ 文件不存在: {img_path}")
    else:
        # 默认随机分析5张
        sample_analysis(5)


if __name__ == "__main__":
    main()
