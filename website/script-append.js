// 替换Gallery渲染逻辑，优化筛选
let galleryRendered = false;
let currentFilter = 'all';

function renderGalleryOnce() {
    if (galleryRendered) return;
    galleryRendered = true;

    const grid = document.getElementById('galleryGrid');
    const fragment = document.createDocumentFragment();

    galleryItems.forEach((item, index) => {
        const div = document.createElement('div');
        div.className = 'gallery-item';
        div.dataset.category = item.category;
        div.dataset.index = index;
        div.onclick = () => openModal(item.id);
        div.innerHTML = `<img src="${item.image}" alt="" class="gallery-item-image" loading="lazy">`;
        fragment.appendChild(div);
    });

    grid.appendChild(fragment);
}

function filterGallery(filter) {
    currentFilter = filter;
    const items = document.querySelectorAll('.gallery-item');

    items.forEach(item => {
        const category = item.dataset.category;
        if (filter === 'all' || category === filter) {
            item.style.display = 'block';
        } else {
            item.style.display = 'none';
        }
    });
}

function initFiltersOptimized() {
    const tabs = document.querySelectorAll('.filter-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            filterGallery(tab.dataset.filter);
        });
    });
}

// Tab切换逻辑
function initTabs() {
    const navLinks = document.querySelectorAll('.nav-link[data-tab]');

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            const tabId = link.dataset.tab;

            // 更新导航
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            // 更新内容
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.getElementById(`${tabId}Tab`).classList.add('active');

            // 如果切换到gallery，确保已渲染
            if (tabId === 'gallery') {
                renderGalleryOnce();
            }
        });
    });
}

// 替换旧的初始化
document.addEventListener('DOMContentLoaded', () => {
    renderGalleryOnce();
    initFiltersOptimized();
    initTabs();
    initRatingButtons();
});
