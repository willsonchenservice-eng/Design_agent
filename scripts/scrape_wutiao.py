#!/usr/bin/env python3
"""
Scrape all images from wutiao.toolpai.com and save to our library
"""

import os
import sys
import requests
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse
import hashlib

# Create directories
PROJECT_ROOT = Path(__file__).parent.parent
IMAGES_DIR = PROJECT_ROOT / "website" / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

DOWNLOAD_DIR = PROJECT_ROOT / "downloaded_images"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Headers to mimic a browser
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "Referer": "https://wutiao.toolpai.com/"
}

def get_file_hash(content):
    """Generate a hash for file content to avoid duplicates"""
    return hashlib.sha256(content).hexdigest()[:16]

def download_image(url, save_dir):
    """Download an image from URL"""
    try:
        print(f"Downloading: {url}")
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()

        content = response.content
        file_hash = get_file_hash(content)

        # Determine file extension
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
            # Try to get extension from URL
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
                ext = 'jpg'  # default

        filename = f"{file_hash}.{ext}"
        filepath = save_dir / filename

        if not filepath.exists():
            with open(filepath, 'wb') as f:
                f.write(content)
            print(f"  Saved: {filepath}")
            return True
        else:
            print(f"  Already exists: {filepath}")
            return False

    except Exception as e:
        print(f"  Failed to download {url}: {e}")
        return False

def get_all_image_urls():
    """Get all image URLs from the website"""
    print("=" * 60)
    print("Wutiao Image Scraper")
    print("=" * 60)

    # Common image patterns for this kind of site
    base_urls = [
        "https://wutiao.toolpai.com/",
        # We could add more URLs if needed
    ]

    image_urls = []

    # For now, let's provide instructions on how to get image URLs
    print("\n📋 To download images from wutiao.toolpai.com:")
    print("1. Open https://wutiao.toolpai.com/ in Chrome")
    print("2. Open DevTools (Cmd+Option+I / F12)")
    print("3. Go to Network tab")
    print("4. Refresh the page and browse the site")
    print("5. Filter by 'Images' in Network tab")
    print("6. Right-click on any image request -> Copy -> Copy all as cURL (bash)")
    print("7. Or use the Copy as cURL extension to get all image URLs")
    print("\nAlternative: Use the Browser DevTools to find all image URLs")

    # Let's try a different approach - use requests to get the page
    print("\n🔍 Trying to fetch the page...")
    try:
        response = requests.get("https://wutiao.toolpai.com/", headers=HEADERS, timeout=30)
        print(f"Response status: {response.status_code}")

        # Look for common image hosting patterns
        content = response.text

        # Check for common patterns
        import re
        # Look for URLs that look like images
        patterns = [
            r'https?://[^\s<>\"]+\.(?:png|jpg|jpeg|webp|gif)',
            r'src="([^"]+\.(?:png|jpg|jpeg|webp|gif)[^"]*)"',
            r'url\([\'"]?([^\'"]+\.(?:png|jpg|jpeg|webp|gif)[^\'"]*)[\'"]?\)',
            r'"([^"]+\.(?:png|jpg|jpeg|webp|gif)[^"]*)"',
        ]

        found_urls = []
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            found_urls.extend(matches)

        print(f"Found {len(found_urls)} potential image URLs")

        # Filter unique
        unique_urls = []
        seen = set()
        for url in found_urls:
            if url.startswith('//'):
                url = 'https:' + url
            elif url.startswith('/'):
                url = urljoin('https://wutiao.toolpai.com/', url)

            if url not in seen:
                seen.add(url)
                unique_urls.append(url)

        print(f"After deduplication: {len(unique_urls)} URLs")

        # Try to download each
        downloaded = 0
        for i, url in enumerate(unique_urls[:50]):  # Limit to 50 for safety
            print(f"\n[{i+1}/{len(unique_urls)}]")
            if download_image(url, DOWNLOAD_DIR):
                downloaded += 1
            time.sleep(0.5)  # Be nice

        print(f"\n✅ Downloaded {downloaded} images to {DOWNLOAD_DIR}")

    except Exception as e:
        print(f"Error: {e}")

    print("\n" + "=" * 60)
    print("Alternative approach:")
    print("1. Browse wutiao.toolpai.com and save images you like manually")
    print("2. Save them to the website/images/ folder")
    print("3. Then run sync-eagle.py to add them to your library")

if __name__ == "__main__":
    get_all_image_urls()
