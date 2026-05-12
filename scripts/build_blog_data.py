#!/usr/bin/env python3
"""
构建博客数据，生成blog-data.js供前端使用
"""
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
BLOG_DIR = PROJECT_ROOT / "blog"
WEBSITE_DIR = PROJECT_ROOT / "website"


def build_blog_data():
    """构建博客数据"""
    if not BLOG_DIR.exists():
        print("没有博客数据")
        return

    blog_posts = []
    for json_file in BLOG_DIR.glob("*.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                blog_posts.append(json.load(f))
        except Exception:
            pass

    # 按时间倒序
    blog_posts.sort(key=lambda p: p.get('timestamp', ''), reverse=True)

    # 生成JS文件
    js_content = f"const blogPosts = {json.dumps(blog_posts, ensure_ascii=False, indent=2)};\n"

    output_file = WEBSITE_DIR / "blog-data.js"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(js_content)

    print(f"✅ 已生成博客数据: {output_file} ({len(blog_posts)} 篇)")


if __name__ == "__main__":
    build_blog_data()
