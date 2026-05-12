// Blog rendering logic
let currentBlogPost = null;

function renderBlog() {
    const grid = document.getElementById('blogGrid');

    if (!blogPosts || blogPosts.length === 0) {
        grid.innerHTML = `
            <div class="blog-empty">
                还没有审美思考...<br>
                等待灵感来临
            </div>
        `;
        return;
    }

    grid.innerHTML = blogPosts.map((post, index) => `
        <div class="blog-card" onclick="openBlogModal(${index})">
            <div class="blog-date">${post.date}</div>
            <h4 class="blog-title">${escapeHtml(post.title)}</h4>
            <p class="blog-preview">${escapeHtml(post.content.replace(/\n/g, ' '))}</p>
        </div>
    `).join('');
}

function renderBlogContentWithImages(content, images) {
    let html = escapeHtml(content);

    // 替换 [IMAGE:X] 标签为图片
    if (images && images.length > 0) {
        for (const img of images) {
            const tag = `[IMAGE:${img.ref}]`;
            const imageHtml = `
                <div class="blog-image-container">
                    <img src="${escapeHtml(img.path)}" alt="" class="blog-image">
                </div>
            `;
            html = html.replace(new RegExp(escapeRegExp(tag), 'g'), imageHtml);
        }
    }

    // 替换换行
    html = html.replace(/\n/g, '<br><br>');
    return html;
}

function escapeRegExp(string) {
    return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function openBlogModal(index) {
    currentBlogPost = blogPosts[index];

    const modalHtml = `
        <div class="modal" id="blogModal" style="display: block;">
            <div class="modal-backdrop" onclick="closeBlogModal()"></div>
            <div class="blog-modal-content">
                <div class="blog-modal-body">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px;">
                        <div>
                            <div class="blog-modal-date">${currentBlogPost.date}</div>
                            <h3 class="blog-modal-title">${escapeHtml(currentBlogPost.title)}</h3>
                        </div>
                        <button class="close-btn" onclick="closeBlogModal()">×</button>
                    </div>
                    <div class="blog-modal-text">
                        ${renderBlogContentWithImages(currentBlogPost.content, currentBlogPost.images)}
                    </div>
                </div>
            </div>
        </div>
    `;

    // 移除旧的
    const oldModal = document.getElementById('blogModal');
    if (oldModal) oldModal.remove();

    // 添加新的
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    document.body.style.overflow = 'hidden';
}

function closeBlogModal() {
    const modal = document.getElementById('blogModal');
    if (modal) modal.remove();
    document.body.style.overflow = '';
    currentBlogPost = null;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

document.addEventListener('DOMContentLoaded', () => {
    renderBlog();
});
