#!/usr/bin/env python3
"""
Advanced web scraper for wutiao.toolpai.com
Uses requests and BeautifulSoup, can handle dynamic content patterns
"""

import os
import sys
import time
import json
import hashlib
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import re

PROJECT_ROOT = Path(__file__).parent.parent
IMAGES_DIR = PROJECT_ROOT / "website" / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

DOWNLOAD_DIR = PROJECT_ROOT / "downloaded_images"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "Referer": "https://wutiao.toolpai.com/"
}

def get_file_hash(content):
    return hashlib.sha256(content).hexdigest()[:12]

def download_image(url, save_dir, index):
    try:
        print(f"  Downloading [{index}]: {url[:60]}...")
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()

        content = response.content
        file_hash = get_file_hash(content)

        content_type = response.headers.get('content-type', '')
        if 'png' in content_type:
            ext = 'png'
        elif 'jpg' in content_type or 'jpeg' in content_type:
            ext = 'jpg'
        elif 'webp' in content_type:
            ext = 'webp'
        elif 'gif' in content_type:
            ext = 'gif'
        else:
            parsed = urlparse(url)
            path = parsed.path.lower()
            if path.endswith('.png'):
                ext = 'png'
            elif path.endswith('.jpg') or path.endswith('.jpeg'):
                ext = 'jpg'
            elif path.endswith('.webp'):
                ext = 'webp'
            elif path.endswith('.gif'):
                ext = 'gif'
            else:
                ext = 'jpg'

        filename = f"wutiao_{file_hash}.{ext}"
        filepath = save_dir / filename

        if not filepath.exists():
            with open(filepath, 'wb') as f:
                f.write(content)
            print(f"    ✅ Saved: {filename}")
            return True
        else:
            print(f"    ℹ️  Already exists")
            return True

    except Exception as e:
        print(f"    ❌ Failed: {e}")
        return False

def extract_images_from_html(url):
    print("=" * 60)
    print("Wutiao Advanced Scraper")
    print("=" * 60)

    print(f"\n🔍 Fetching: {url}")

    try:
        session = requests.Session()
        session.headers.update(HEADERS)

        # Get main page
        response = session.get(url, timeout=30)
        print(f"  Status: {response.status_code}")

        # Look for common image patterns
        content = response.text

        # Common CDN patterns
        patterns = [
            r'https?://[^\s<>\"]+\.(?:png|jpg|jpeg|webp|gif)',
            r'https?://[^\s<>\"]*?(?:image|img|photo|screenshot)[^\s<>\"]*',
        ]

        all_urls = set()
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if match.startswith('//'):
                    match = 'https:' + match
                all_urls.add(match)

        # Try to extract from script tags (Next.js data)
        soup = BeautifulSoup(content, 'html.parser')
        for script in soup.find_all('script'):
            if script.string:
                script_content = script.string
                # Look for URLs in JSON data
                urls_in_script = re.findall(r'https?://[^\s\"\'\\]+', script_content)
                for u in urls_in_script:
                    if any(ext in u.lower() for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']):
                        all_urls.add(u)

        # Also try to find img tags
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src') or img.get('data-srcset')
            if src:
                if isinstance(src, str):
                    urls = src.split(',')
                    for u in urls:
                        u = u.strip()
                        if u.startswith('//'):
                            u = 'https:' + u
                        elif u.startswith('/'):
                            u = urljoin(url, u)
                        if u:
                            all_urls.add(u)

        print(f"\n🔍 Found {len(all_urls)} potential image URLs")

        # Filter and prioritize
        filtered_urls = []
        for u in all_urls:
            u = u.rstrip('\'\"')
            if len(u) < 200:
                filtered_urls.append(u)

        filtered_urls = list(filtered_urls)[:100]  # Limit to 100

        print(f"📥 Downloading {len(filtered_urls)} images...")

        downloaded = 0
        for i, url in enumerate(filtered_urls, 1):
            if download_image(url, DOWNLOAD_DIR, i):
                downloaded += 1
            time.sleep(0.3)

        print(f"\n✅ Done! Downloaded {downloaded} images to:")
        print(f"   {DOWNLOAD_DIR}")

        # Also copy to website images folder
        print(f"\n📋 Copying to website/images/ folder...")
        import shutil
        copied = 0
        for file in DOWNLOAD_DIR.iterdir():
            if file.is_file():
                dest = IMAGES_DIR / file.name
                if not dest.exists():
                    shutil.copy2(file, dest)
                    copied += 1

        print(f"   Copied {copied} new images to website/images/")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)

if __name__ == "__main__":
    extract_images_from_html("https://wutiao.toolpai.com/")
