#!/usr/bin/env python3
"""
测试单次视觉分析
"""
import os
import sys
import json
import base64
import requests
from pathlib import Path

# 配置
ARK_API_KEY = "ark-1e6d740a-1b09-4074-bb07-b6458d5562a5-0a042"
API_ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/responses"
VISION_MODEL = "ep-20260424101205-jpjnh"

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
WEBSITE_DIR = PROJECT_ROOT / "website"


def test_single_image():
    # 找一个图片
    images_dir = WEBSITE_DIR / "images"
    test_image = None
    for img in images_dir.glob("*.png"):
        test_image = img
        break
    if not test_image:
        for img in images_dir.glob("*.jpg"):
            test_image = img
            break

    if not test_image:
        print("没找到图片")
        return

    print(f"测试图片: {test_image}")

    # 编码图片
    with open(test_image, "rb") as f:
        base64_image = base64.b64encode(f.read()).decode('utf-8')
    image_ext = test_image.suffix.lower()[1:]

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}"
    }

    prompt = """请分析这张设计作品，提取以下信息并以JSON格式返回：
{
    "style": "设计风格",
    "colors": ["颜色1", "颜色2"],
    "quality_score": 0-10
}
只返回JSON。"""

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

    response = requests.post(API_ENDPOINT, headers=headers, json=data, timeout=120)
    print(f"状态码: {response.status_code}")
    print(f"完整响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


if __name__ == "__main__":
    test_single_image()
