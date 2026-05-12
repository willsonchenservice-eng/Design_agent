# 🎨 Wutiao 图片抓取 - 超简单指南

## 🚀 最简单的方法：

### 方法一：浏览器控制台脚本（推荐！）

1. **打开** https://wutiao.toolpai.com/ 在 Chrome 中
2. **右键** → **Inspect** (或按 `Cmd+Option+I` / `F12`)
3. **点击** "Console" 标签
4. **复制** 下面的代码，**粘贴** 到控制台，**按回车**！

```javascript
// ✨ Wutiao 图片一键下载脚本 ✨
console.log('%c🎨 Wutiao Image Downloader', 'font-size: 20px; font-weight: bold;');
const urls = Array.from(new Set([
    ...Array.from(document.querySelectorAll('img')).map(i => i.src || i.dataset.src),
    ...Array.from(document.querySelectorAll('*')).map(e => {
        const m = e.style.backgroundImage.match(/url\(['"]?([^'"()]+)['"]?\)/);
        return m ? m[1] : null;
    }).filter(Boolean),
    ...performance.getEntriesByType('resource').map(e => e.name)
])).filter(u => u && (u.includes('.png') || u.includes('.jpg') || u.includes('.webp') || u.includes('.gif') || u.includes('image')));

urls.forEach(u => {
    const a = document.createElement('a');
    a.href = u;
    a.download = 'wutiao_' + Date.now() + '_' + Math.random().toString(36).substring(7) + '.' + (u.includes('.png') ? 'png' : u.includes('.webp') ? 'webp' : u.includes('.gif') ? 'gif' : 'jpg');
    a.click();
});

console.log('%c✅ 正在下载', urls.length, '张图片！', 'font-size: 16px; color: green;');
console.log('');
console.log('📂 图片会自动保存到 Downloads 文件夹');
console.log('💡 下载完后运行: python3 scripts/import_images.py');
```

## 📥 下载完后：

图片会自动保存到 Downloads 文件夹！然后运行：

```bash
python3 scripts/import_images.py
```

这会自动把图片导入到 `website/images/`！

## 🎯 方法二：用我准备好的浏览器脚本

1. 打开 https://wutiao.toolpai.com/
2. 打开 DevTools (Cmd+Option+I)
3. 打开 scripts/browser_scraper.js
4. 复制整个文件内容
5. 粘贴到浏览器控制台运行
6. 选择下载！

## 📂 导入到画廊

下载完图片后，你可以：

1. 把图片移动到 `website/images/` 文件夹
2. 编辑 `website/script.js`，在 `galleryItems` 数组添加新作品

## 💡 技巧：

- 先在 wutiao 网站上滚动浏览，加载更多图片
- 然后再运行脚本，这样会下载更多！
- 下载时可能需要允许浏览器下载多个文件

## 🎨 我们的网站已经在运行：

访问：**http://localhost:8000**
