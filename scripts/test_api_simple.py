#!/usr/bin/env python3
"""
简化版测试 - 使用最小必要参数
"""
import requests
import json

ARK_API_KEY = "ark-93c271a0-570e-42ca-b5d5-c51ec8869634-96650"
API_ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
MODEL = "ep-20260422145654-8s5x2"


def test_api():
    print("=" * 60)
    print("测试火山引擎 API (简化版)")
    print("=" * 60)

    # 测试用提示词
    prompt = "minimal UI dashboard design, high information density"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}"
    }

    # 简化版参数
    data = {
        "model": MODEL,
        "prompt": prompt,
        "n": 1,
        "size": "1024x1024",
        "response_format": "url"
    }

    print(f"\n提示词: {prompt}")
    print(f"\n请求数据: {json.dumps(data, indent=2)}")
    print("\n调用 API...")

    try:
        response = requests.post(API_ENDPOINT, headers=headers, json=data)
        print(f"\n状态码: {response.status_code}")
        print(f"响应内容: {response.text}")

        response.raise_for_status()
        result = response.json()

        print(f"\n✅ API 调用成功!")

        if 'data' in result and len(result['data']) > 0:
            image_url = result['data'][0].get('url')
            if image_url:
                print(f"\n图片 URL: {image_url}")

        return True

    except Exception as e:
        print(f"\n❌ API 调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_api()
