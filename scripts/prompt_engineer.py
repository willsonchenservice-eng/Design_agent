#!/usr/bin/env python3
"""
设计品味提示词工程师
基于 taste/profile.yaml 生成高质量生图提示词
"""

import yaml
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
TASTE_PROFILE = PROJECT_ROOT / "taste/profile.yaml"


def load_taste_profile():
    """加载设计品味档案"""
    with open(TASTE_PROFILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def generate_ui_dashboard_prompt():
    """生成 Dashboard UI 设计提示词"""
    return """
UI interface design, dashboard design, high information density, functionalist aesthetics, function first, concise and restrained, gray color palette, warm gray background (#f5f5f5, #fafafa), delicate hierarchical relationships, establish hierarchy through font weight and spacing, no strong contrast, subtle rounded corners (2-6px), subtle borders and shadows, modern minimalism, data visualization, clear information architecture, high quality UI, product design, high information density, light interface, function-oriented design, subtle gradients, soft shadows, clean typography
--ar 16:9
--style raw
"""


def generate_mobile_app_prompt():
    """生成移动端 APP 设计提示词"""
    return """
mobile app design, iOS interface, high information density, clean and concise, functionalist design, restrained color palette, warm gray background, subtle hierarchy, slight rounded corners (4-6px), minimal decoration, clear information architecture, modern UI design, product design, SF Pro font, subtle shadows, no excessive animation, information dense layout
--ar 9:16
--style raw
"""


def generate_landing_page_prompt():
    """生成 Landing Page 设计提示词"""
    return """
landing page design, website design, high information density, functionalist aesthetics, clean layout, warm gray and neutral color palette, subtle hierarchy through typography and spacing, slight rounded corners, restrained use of accent colors, modern web design, clear content hierarchy, minimal decorative elements, content-focused design
--ar 16:9
--style raw
"""


def generate_logo_prompt():
    """生成 Logo/品牌设计提示词"""
    return """
brand logo design, minimal and modern, functionalist aesthetics, geometric shapes, restrained color palette (black, white, warm grays), subtle details, no excessive decoration, timeless design, clear and memorable, high quality brand design, minimalist logo
--ar 1:1
--style raw
"""


def generate_prompt(category: str = "ui"):
    """根据分类生成提示词"""
    prompts = {
        "dashboard": generate_ui_dashboard_prompt,
        "ui": generate_ui_dashboard_prompt,
        "mobile": generate_mobile_app_prompt,
        "landing": generate_landing_page_prompt,
        "logo": generate_logo_prompt,
        "brand": generate_logo_prompt,
    }

    func = prompts.get(category, generate_ui_dashboard_prompt)
    return func()


def main():
    print("=" * 60)
    print("Design Taste - 提示词工程师")
    print("=" * 60)

    print("\n可用分类:")
    print("  - dashboard / ui (仪表盘/UI界面)")
    print("  - mobile (移动端 APP)")
    print("  - landing (Landing Page)")
    print("  - logo / brand (Logo/品牌)")

    category = input("\n选择分类 (默认 ui): ").strip() or "ui"

    prompt = generate_prompt(category)

    print(f"\n提示词 (用于 {category}):")
    print("=" * 60)
    print(prompt)
    print("=" * 60)


if __name__ == "__main__":
    main()
