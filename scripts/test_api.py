#!/usr/bin/env python3
"""
快速测试火山引擎 API - 使用 2K 尺寸
"""
import requests

ARK_API_KEY = "ark-93c271a0-570e-42ca-b5d5-c51ec8869634-96650"
API_ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
MODEL = "ep-20260422145654-8s5x2"


def test_api():
    print("=" * 60)
    print("测试火山引擎 API")
    print("=" * 60)

    # 测试用简单提示词
    prompt = "minimal UI dashboard design, high information density, warm gray background"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}"
    }

    data = {
        "model": MODEL,
        "prompt": prompt,
        "sequential_image_generation": "disabled",
        "response_format": "url",
        "size": "2K",
        "stream": False,
        "watermark": False
    }

    print(f"\n测试提示词: {prompt}")
    print("\n调用 API...")

    try:
        response = requests.post(API_ENDPOINT, headers=headers, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        response.raise_for_status()

        result = response.json()

        print(f"\n✅ API 调用成功!")

        if 'data' in result and len(result['data']) > 0:
            image_url = result['data'][0].get('url')
            if image_url:
                print(f"\n图片 URL: {image_url}")
                print("\n你可以直接在浏览器中打开这个链接查看图片!")

        return True

    except Exception as e:
        print(f"\n❌ API 调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_api()
