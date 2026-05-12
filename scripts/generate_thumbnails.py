#!/usr/bin/env python3
import os
from PIL import Image
import math

def generate_thumbnail(image_path, output_dir, max_size=400, quality=50):
    """生成缩略图"""
    try:
        with Image.open(image_path) as img:
            # 计算缩放比例
            ratio = min(max_size / img.width, max_size / img.height)
            if ratio >= 1:
                # 原图已经很小了，直接复制
                new_size = (img.width, img.height)
            else:
                new_size = (math.floor(img.width * ratio), math.floor(img.height * ratio))

            # 调整大小
            img.thumbnail(new_size, Image.Resampling.LANCZOS)

            # 生成输出路径
            rel_path = os.path.relpath(image_path, os.path.join(os.path.dirname(__file__), '../website/images'))
            output_path = os.path.join(output_dir, rel_path)

            # 确保目录存在
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # 根据扩展名选择保存格式
            ext = os.path.splitext(image_path)[1].lower()
            if ext in ['.jpg', '.jpeg']:
                img.save(output_path, 'JPEG', quality=quality, optimize=True)
            elif ext == '.png':
                # PNG 用压缩
                img.save(output_path, 'PNG', optimize=True)
            elif ext == '.webp':
                img.save(output_path, 'WebP', quality=quality)
            else:
                # 其他格式默认保存为 JPEG
                output_path = os.path.splitext(output_path)[0] + '.jpg'
                img.save(output_path, 'JPEG', quality=quality, optimize=True)

            print(f'✓ {rel_path} -> {os.path.basename(output_path)} ({new_size[0]}x{new_size[1]})')
            return True
    except Exception as e:
        print(f'✗ {image_path}: {e}')
        return False

def main():
    base_dir = os.path.dirname(__file__)
    images_dir = os.path.join(base_dir, '../website/images')
    thumbs_dir = os.path.join(base_dir, '../website/images_thumbs')

    print('Generating thumbnails...')
    print(f'Images: {images_dir}')
    print(f'Thumbs: {thumbs_dir}')
    print('-' * 60)

    count = 0
    for root, dirs, files in os.walk(images_dir):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif')):
                image_path = os.path.join(root, file)
                if generate_thumbnail(image_path, thumbs_dir, max_size=400, quality=50):
                    count += 1

    print('-' * 60)
    print(f'Total: {count} thumbnails generated')

if __name__ == '__main__':
    main()
