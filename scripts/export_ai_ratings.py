#!/usr/bin/env python3
"""
导出 AI 评分数据到网站可用的 JSON 格式
"""
import os
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
FEEDBACK_ARCHIVE = PROJECT_ROOT / "feedback/archive"
OUTPUT_FILE = PROJECT_ROOT / "website/ai-ratings.json"


def extract_image_id(image_path):
    """从图片路径提取 ID"""
    if not image_path:
        return None

    # 从路径中提取文件名（不含扩展名）
    path = Path(image_path)
    filename = path.stem

    # 如果是 corpus_xxxx 格式，直接用
    if filename.startswith('corpus_'):
        return filename

    # 否则尝试从路径中提取
    # 比如 images/xxx/yyy.jpg -> xxx_yyy
    parts = []
    for part in path.parts:
        if part == 'images' or part == 'website':
            continue
        parts.append(part.replace('.', '_').replace(' ', '_'))

    if parts:
        return '_'.join(parts)

    return filename


def main():
    print("=" * 60)
    print("📊 导出 AI 评分数据")
    print("=" * 60)

    all_ratings = {}

    if not FEEDBACK_ARCHIVE.exists():
        print("⚠️ 没有找到 feedback/archive 目录")
        return

    # 读取所有 JSONL 文件
    jsonl_files = sorted(FEEDBACK_ARCHIVE.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)

    for jsonl_file in jsonl_files:
        print(f"📄 读取: {jsonl_file.name}")
        try:
            with open(jsonl_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)

                        # 提取 itemId 或 imagePath
                        item_id = data.get('itemId')
                        image_path = data.get('imagePath', '')

                        if not item_id:
                            item_id = extract_image_id(image_path)

                        if not item_id:
                            continue

                        # 构建评分数据
                        rating_data = {
                            'rating': data.get('rating'),
                            'text': data.get('text', ''),
                            'source': 'ai-critic',
                            'timestamp': data.get('timestamp', datetime.now().isoformat())
                        }

                        # 添加分析数据（如果有）
                        if 'analysis' in data:
                            rating_data['analysis'] = data['analysis']

                        # 保留最新的评分
                        if item_id not in all_ratings:
                            all_ratings[item_id] = rating_data
                        else:
                            # 如果已有，比较时间戳，保留新的
                            existing_ts = all_ratings[item_id].get('timestamp', '')
                            new_ts = rating_data.get('timestamp', '')
                            if new_ts > existing_ts:
                                all_ratings[item_id] = rating_data

                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            print(f"⚠️ 读取失败: {e}")

    # 保存结果
    output = {
        'generated_at': datetime.now().isoformat(),
        'ratings': all_ratings,
        'count': len(all_ratings)
    }

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 导出完成: {OUTPUT_FILE}")
    print(f"📊 共 {len(all_ratings)} 个作品的 AI 评分")


if __name__ == "__main__":
    main()
