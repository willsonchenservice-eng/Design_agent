#!/usr/bin/env python3
"""
更新网站 - 同步灵感库和工作记录
"""

import yaml
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"
WEBSITE_DIR = PROJECT_ROOT / "website"
VLOG_DIR = PROJECT_ROOT / "vlog"


def load_taste_profile():
    """加载设计师档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_vlog_entries():
    """加载工作记录"""
    entries = []
    if not VLOG_DIR.exists():
        return entries

    json_files = sorted(VLOG_DIR.glob("*.json"), key=lambda p: p.name, reverse=True)
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                entries.append(json.load(f))
        except Exception:
            pass
    return entries


def generate_vlog_data():
    """生成博客数据文件"""
    entries = load_vlog_entries()

    js_content = "// 工作记录数据\n"
    js_content += "const blogPosts = " + json.dumps(entries, ensure_ascii=False, indent=2) + ";\n"

    with open(WEBSITE_DIR / "blog-data.js", 'w', encoding='utf-8') as f:
        f.write(js_content)

    print(f"✅ 生成了 {len(entries)} 条工作记录")


def main():
    print("=" * 60)
    print("更新网站")
    print("=" * 60)

    profile = load_taste_profile()
    print(f"\n📋 加载设计师档案")

    generate_vlog_data()

    print("\n✅ 网站更新完成!")
    print("   刷新 http://localhost:8000 查看")


if __name__ == "__main__":
    main()
