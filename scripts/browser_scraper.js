/**
 * Wutiao Browser Scraper
 * Copy and paste this into Chrome DevTools Console!
 */

console.log('%c🎨 Wutiao Image Scraper', 'font-size: 20px; font-weight: bold;');
console.log('%cScanning for images...', 'font-size: 14px;');

// Function to extract all images
function extractAllImages() {
    const images = new Set();

    // Get all img tags
    document.querySelectorAll('img').forEach(img => {
        if (img.src) images.add(img.src);
        if (img.dataset.src) images.add(img.dataset.src);
        if (img.dataset.srcset) images.add(img.dataset.srcset);
    });

    // Get from style tags
    document.querySelectorAll('style').forEach(style => {
        const urlPattern = /url\(['"]?([^'"()]+)['"]?\)/g;
        let match;
        while ((match = urlPattern.exec(style.textContent)) !== null) {
            images.add(match[1]);
        }
    });

    // Get from all elements' style attributes
    document.querySelectorAll('*').forEach(el => {
        if (el.style.backgroundImage) {
            const urlPattern = /url\(['"]?([^'"()]+)['"]?\)/;
            const match = el.style.backgroundImage.match(urlPattern);
            if (match) {
                images.add(match[1]);
            }
        }
    });

    // Get from network tab (if we can)
    performance.getEntriesByType('resource').forEach(entry => {
        if (entry.initiatorType === 'img' ||
            entry.name.includes('.png') ||
            entry.name.includes('.jpg') ||
            entry.name.includes('.jpeg') ||
            entry.name.includes('.webp') ||
            entry.name.includes('.gif')) {
            images.add(entry.name);
        }
    });

    // Clean and filter
    const cleanUrls = Array.from(images)
        .filter(url => {
            if (!url) return false;
            if (url.startsWith('data:')) return false;
            if (url.startsWith('//')) url = 'https:' + url;
            if (url.startsWith('/')) url = location.origin + url;
            return url.includes('.png') || url.includes('.jpg') ||
                   url.includes('.jpeg') || url.includes('.webp') ||
                   url.includes('.gif') || url.includes('image');
        })
        .map(url => {
            if (url.startsWith('//')) return 'https:' + url;
            if (url.startsWith('/')) return location.origin + url;
            return url;
        })
        .filter(url => url.length < 2000);

    return [...new Set(cleanUrls)];
}

// Function to download an image
async function downloadImage(url, index) {
    try {
        console.log(`Downloading [${index}]: ${url.substring(0, 60)}...`);
        const response = await fetch(url);
        const blob = await response.blob();

        // Create a download link
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);

        // Guess extension
        let ext = 'jpg';
        if (url.includes('.png')) ext = 'png';
        else if (url.includes('.webp')) ext = 'webp';
        else if (url.includes('.gif')) ext = 'gif';
        else if (response.headers.get('content-type')) {
            const type = response.headers.get('content-type');
            if (type.includes('png')) ext = 'png';
            else if (type.includes('webp')) ext = 'webp';
            else if (type.includes('gif')) ext = 'gif';
        }

        a.download = `wutiao_${Date.now()}_${index}.${ext}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(a.href);

        return true;
    } catch (e) {
        console.log(`Failed: ${e}`);
        return false;
    }
}

// Main function
async function scrapeImages() {
    const urls = extractAllImages();

    console.log(`Found ${urls.length} images!`);
    console.log('%cImage URLs:', 'font-weight: bold;');
    urls.forEach((url, i) => console.log(`  ${i + 1}. ${url}`));

    // Ask user
    const shouldDownload = confirm(`Found ${urls.length} images. Download them?`);

    if (shouldDownload) {
        console.log('Starting downloads...');
        for (let i = 0; i < Math.min(urls.length, 100); i++) {  // Max 100
            await downloadImage(urls[i], i + 1);
            await new Promise(r => setTimeout(r, 300));  // Delay between
        }
        console.log('✅ Done! Check your Downloads folder!');
    } else {
        console.log('Download cancelled.');
    }
}

// Also show a helpful message
console.log('');
console.log('%c📋 How to use:', 'font-weight: bold; font-size: 14px;');
console.log('1. Browse wutiao.toolpai.com and scroll around');
console.log('2. Run: scrapeImages()');
console.log('');
console.log('%cOr copy all image URLs to clipboard:', 'font-weight: bold;');
console.log('');
console.log('If you have trouble downloading, you can copy URLs:');

// Helper function to copy URLs to clipboard
async function copyImageUrls() {
    const urls = extractAllImages();
    const text = urls.join('\n');
    await navigator.clipboard.writeText(text);
    console.log(`✅ Copied ${urls.length} image URLs to clipboard!`);
}

console.log('');
console.log('Run copyImageUrls() to copy all image URLs to clipboard');
console.log('');

// Start automatically
scrapeImages();
