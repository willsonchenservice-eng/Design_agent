#!/usr/bin/env python3
"""
从浏览器导入反馈
让用户粘贴 localStorage 中的反馈，保存到 inbox.jsonl
"""

import sys
import json
from pathlib import Path

# 路径配置
PROJECT_ROOT = Path(__file__).parent.parent
FEEDBACK_INBOX = PROJECT_ROOT / "feedback/inbox.jsonl"


def main():
    print("=" * 60)
    print("Design Taste - 反馈导入工具")
    print("=" * 60)
    print("\n📝 请按以下步骤操作:")
    print("   1. 在浏览器中打开网站")
    print("   2. 打开开发者工具 (F12 或 Cmd+Option+I)")
    print("   3. 切换到 Console 标签")
    print("   4. 运行以下命令:")
    print("      JSON.parse(localStorage.getItem('feedbackInbox') || '[]').forEach(f => console.log(JSON.stringify(f)))")
    print("   5. 复制输出的所有行")
    print("   6. 粘贴到这里，按 Ctrl+D (或 Cmd+D) 结束\n")
    print("-" * 60)
    print("请粘贴反馈 (每行一个 JSON 对象):")
    print("-" * 60)

    # 读取输入
    try:
        lines = sys.stdin.read().splitlines()
    except KeyboardInterrupt:
        print("\n\n❌ 已取消")
        return

    # 解析反馈
    feedbacks = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            fb = json.loads(line)
            feedbacks.append(fb)
        except json.JSONDecodeError as e:
            print(f"⚠️  跳过无效行: {e}")

    if not feedbacks:
        print("\n❌ 没有有效的反馈")
        return

    # 保存到 inbox
    FEEDBACK_INBOX.parent.mkdir(parents=True, exist_ok=True)

    with open(FEEDBACK_INBOX, 'a', encoding='utf-8') as f:
        for fb in feedbacks:
            f.write(json.dumps(fb, ensure_ascii=False) + '\n')

    print(f"\n✅ 成功导入 {len(feedbacks)} 条反馈!")
    print(f"   保存到: {FEEDBACK_INBOX}")
    print("\n下一步:")
    print("   运行 python scripts/iterate_taste.py 进行审美迭代")


if __name__ == "__main__":
    main()
