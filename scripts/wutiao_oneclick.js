/**
 * WUTIAO ONE-CLICK IMAGE DOWNLOADER
 * Copy and paste this entire file into Chrome DevTools Console!
 *
 * Usage:
 * 1. Open https://wutiao.toolpai.com/
 * 2. Open DevTools (Cmd+Option+I / F12)
 * 3. Go to Console
 * 4. Copy+Paste this ENTIRE file
 * 5. Press Enter
 * 6. Type downloadAllImages() and press Enter
 *
 * That's it! All images will download automatically!
 */

console.log('%c🎨 WUTIAO ONE-CLICK DOWNLOADER', 'font-size: 24px; font-weight: bold; color: #2563eb;');
console.log('%c='.repeat(60), 'color: #666;');
console.log('');
console.log('%c📋 Type: downloadAllImages() to start!', 'font-size: 16px; font-weight: bold;');
console.log('%c📋 Or type: copyImageUrls() to copy URLs to clipboard', 'font-size: 14px; color: #666;');
console.log('');

function getAllImageUrls() {
    console.log('%c🔍 Scanning for images...', 'font-weight: bold; color: #2563eb;');

    const urls = new Set();

    // All img tags
    document.querySelectorAll('img').forEach(img => {
        if (img.src && !img.src.startsWith('data:')) urls.add(img.src);
        if (img.dataset.src && !img.dataset.src.startsWith('data:')) urls.add(img.dataset.src);
        if (img.dataset.srcset) {
            img.dataset.srcset.split(',').forEach(part => {
                const url = part.trim().split(' ')[0];
                if (url && !url.startsWith('data:')) urls.add(url);
            });
        }
    });

    // Background images
    document.querySelectorAll('*').forEach(el => {
        const bgImg = el.style.backgroundImage;
        if (bgImg) {
            const match = bgImg.match(/url\(['"]?([^'"()]+)['"]?\)/);
            if (match && !match[1].startsWith('data:')) {
                urls.add(match[1]);
            }
        }
    });

    // Performance entries (network)
    performance.getEntriesByType('resource').forEach(entry => {
        const url = entry.name;
        if (url && !url.startsWith('data:')) {
            if (url.includes('.png') || url.includes('.jpg') ||
                url.includes('.jpeg') || url.includes('.webp') ||
                url.includes('.gif') || url.includes('image')) {
                urls.add(url);
            }
        }
    });

    // Clean and normalize URLs
    const cleanUrls = Array.from(urls)
        .filter(url => url && url.length < 2000)
        .map(url => {
            if (url.startsWith('//')) return 'https:' + url;
            if (url.startsWith('/')) return location.origin + url;
            return url;
        });

    const finalUrls = Array.from(new Set(cleanUrls));

    console.log(`%c✅ Found ${finalUrls.length} images!`, 'font-weight: bold; color: green;');

    return finalUrls;
}

async function downloadImage(url, index, total) {
    try {
        console.log(`[${index}/${total}] Downloading: ${url.substring(0, 50)}...`);

        const response = await fetch(url);
        const blob = await response.blob();

        // Determine extension
        let ext = 'jpg';
        const contentType = response.headers.get('content-type') || '';
        if (contentType.includes('png') || url.includes('.png')) ext = 'png';
        else if (contentType.includes('webp') || url.includes('.webp')) ext = 'webp';
        else if (contentType.includes('gif') || url.includes('.gif')) ext = 'gif';
        else if (contentType.includes('jpeg') || url.includes('.jpeg')) ext = 'jpg';

        const filename = `wutiao_${Date.now()}_${index}.${ext}`;

        // Download
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(a.href);

        return true;
    } catch (e) {
        console.log(`   ❌ Failed: ${e.message}`);
        return false;
    }
}

async function downloadAllImages() {
    const urls = getAllImageUrls();

    if (urls.length === 0) {
        console.log('%c❌ No images found! Scroll around the page first and try again.', 'font-weight: bold; color: red;');
        return;
    }

    const confirmStr = `Download ${urls.length} images?`;
    if (!confirm(confirmStr)) {
        console.log('Download cancelled.');
        return;
    }

    console.log('');
    console.log('%c🚀 Starting download...', 'font-size: 18px; font-weight: bold; color: #2563eb;');
    console.log('');

    let success = 0;
    for (let i = 0; i < urls.length; i++) {
        if (await downloadImage(urls[i], i + 1, urls.length)) {
            success++;
        }
        await new Promise(r => setTimeout(r, 300)); // Be nice
    }

    console.log('');
    console.log('%c='.repeat(60), 'color: #666;');
    console.log(`%c✅ Download complete! ${success}/${urls.length} images downloaded!`, 'font-size: 16px; font-weight: bold; color: green;');
    console.log('');
    console.log('%c📂 Check your Downloads folder!', 'font-weight: bold;');
    console.log('');
    console.log('%c💡 Next step:', 'font-weight: bold; color: #666;');
    console.log('   Run in your terminal: python3 scripts/import_images.py');
    console.log('');
}

async function copyImageUrls() {
    const urls = getAllImageUrls();
    const text = urls.join('\n');
    await navigator.clipboard.writeText(text);
    console.log('%c✅ Copied to clipboard!', 'font-weight: bold; color: green;');
    console.log(`   ${urls.length} image URLs`);
}

// Auto-run a scan
getAllImageUrls();

console.log('');
console.log('%c💡 Scroll around the page to load more images, then run downloadAllImages()!', 'font-style: italic; color: #888;');
