#!/usr/bin/env python3
"""
基于设计品味的生图脚本
调用火山引擎 API 生成符合我们审美的图片
"""
import os
import sys
import json
import requests
from datetime import datetime
from pathlib import Path
import yaml

# 配置
ARK_API_KEY = "ark-93c271a0-570e-42ca-b5d5-c51ec8869634-96650"
API_ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
MODEL = "ep-20260422145654-8s5x2"

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
GENERATIONS_DIR = PROJECT_ROOT / "generations"


def load_taste_profile():
    """加载设计品味档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def generate_ui_prompt(profile=None):
    """基于审美档案生成 UI 设计风格提示词"""
    base_prompt = """UI interface design, dashboard design, high information density, functionalist aesthetics, function first, concise and restrained, delicate hierarchical relationships, establish hierarchy through font weight and spacing, no strong contrast, subtle rounded corners (2-6px), subtle borders and shadows, modern minimalism, data visualization, clear information architecture, high quality UI, product design"""

    if profile:
        # 添加偏好风格
        styles = profile.get('preferred_styles', [])
        if styles:
            base_prompt += f", {', '.join(styles)} style"

        # 添加偏好颜色
        colors = profile.get('preferred_colors', [])
        if colors:
            base_prompt += f", color palette including {', '.join(colors[:3])}"

        # 获取视觉tokens
        visual_tokens = profile.get('visual_tokens', {})
        color_prefs = visual_tokens.get('color', {})
        if 'background' in color_prefs:
            base_prompt += f", background {color_prefs['background']}"

    return base_prompt


def generate_image(prompt: str, size: str = "2K"):
    """调用火山引擎 API 生成图片"""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}"
    }
    data = {
        "model": MODEL,
        "prompt": prompt,
        "sequential_image_generation": "disabled",
        "response_format": "url",
        "size": size,
        "stream": False,
        "watermark": False
    }
    try:
        response = requests.post(API_ENDPOINT, headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"API 请求失败: {e}")
        return None


def save_generation_result(result, prompt):
    """保存生成结果"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = GENERATIONS_DIR / f"run_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)

    with open(run_dir / "result.json", 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    with open(run_dir / "prompt.txt", 'w', encoding='utf-8') as f:
        f.write(prompt)

    if 'data' in result and len(result['data']) > 0:
        image_url = result['data'][0].get('url')
        if image_url:
            try:
                img_response = requests.get(image_url)
                img_response.raise_for_status()
                with open(run_dir / "image.jpg", 'wb') as f:
                    f.write(img_response.content)
                print(f"✅ 图片已保存到: {run_dir / 'image.jpg'}")
            except Exception as e:
                print(f"❌ 下载图片失败: {e}")
    print(f"\n📁 结果已保存: {run_dir}")
    return run_dir


def main():
    print("=" * 60)
    print("Design Taste - AI 生图工具")
    print("=" * 60)

    # 加载审美档案
    profile = load_taste_profile()
    print(f"✅ 加载审美档案 (已进化 {profile.get('feedback_count', 0)} 次)")

    prompt = generate_ui_prompt(profile)

    print(f"\n🎨 提示词:")
    print("-" * 60)
    print(prompt)
    print("-" * 60)

    print("\n🚀 调用火山引擎 API...")
    result = generate_image(prompt)

    if result:
        print("✅ API 调用成功!")

        if 'data' in result and len(result['data']) > 0:
            image_url = result['data'][0].get('url')
            if image_url:
                print(f"\n🌐 图片 URL: {image_url}")

        save_generation_result(result, prompt)
    else:
        print("❌ 生成失败")


if __name__ == "__main__":
    main()
