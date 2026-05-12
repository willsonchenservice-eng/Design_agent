#!/usr/bin/env python3
"""
视觉驱动的完整审美进化流程
1. 随机选择图片
2. 用视觉模型分析
3. 更新审美档案
4. 写一篇审美思考博客
5. 生成新设计
"""
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
SCRIPTS_DIR = PROJECT_ROOT / "scripts"


def run_script(script_name, *args):
    """运行一个脚本"""
    script_path = SCRIPTS_DIR / script_name
    cmd = [sys.executable, str(script_path)] + list(args)
    print(f"\n{'='*60}")
    print(f"🚀 运行: {script_name}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    return result.returncode == 0


def main():
    print("=" * 60)
    print("🎨 完整视觉审美进化流水线")
    print("=" * 60)

    # 1. 视觉分析图片
    if not run_script("visual_analyze.py"):
        print("\n⚠️  视觉分析可能未完成，但继续...")

    # 2. 基于视觉分析进化审美
    if not run_script("evolve_with_vision.py"):
        print("\n❌ 审美进化失败")
        return

    # 3. 写一篇审美思考博客
    print("\n" + "="*60)
    print("✍️  灵感来临，写一篇博客...")
    print("="*60)
    run_script("write_blog.py", "force")

    # 4. 构建博客数据
    run_script("build_blog_data.py")

    # 5. 生成新设计
    print("\n" + "="*60)
    print("✨ 审美进化完成！现在可以生成新设计了")
    print("="*60)
    print("\n运行: python scripts/generate_image.py")


if __name__ == "__main__":
    main()
