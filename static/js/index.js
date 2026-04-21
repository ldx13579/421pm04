const IndexPage = {
    currentPage: 1,
    currentType: '',
    currentKeyword: '',
    
    async init() {
        await Utils.Auth.check();
        Utils.Navigation.updateNav();
        this.updateUI();
        this.bindEvents();
        await this.loadAnnouncements();
        await this.loadPosts();
    },
    
    updateUI() {
        this.updateUserCard();
        this.updatePublishBtn();
    },
    
    updateUserCard() {
        const userCard = document.getElementById('userCard');
        if (!userCard) return;
        
        if (Utils.Auth.currentUser) {
            const user = Utils.Auth.currentUser;
            userCard.innerHTML = `
                <div class="profile-header" style="margin-bottom: 0; gap: 15px;">
                    <div class="profile-avatar" style="width: 60px; height: 60px; font-size: 24px;">
                        ${Utils.getAvatarInitial(user.nickname || user.username)}
                    </div>
                    <div>
                        <h3 style="margin-bottom: 5px;">${user.nickname || user.username}</h3>
                        <p style="color: #666; font-size: 13px;">${user.email}</p>
                    </div>
                </div>
            `;
        }
    },
    
    updatePublishBtn() {
        const publishBtn = document.getElementById('publishBtn');
        const loginBtn = document.getElementById('loginBtn');
        
        if (!publishBtn || !loginBtn) return;
        
        if (Utils.Auth.currentUser) {
            publishBtn.classList.remove('btn-disabled');
            publishBtn.removeAttribute('title');
            loginBtn.classList.add('hidden');
        } else {
            publishBtn.classList.add('btn-disabled');
            publishBtn.setAttribute('title', '请先登录后再发布内容');
            loginBtn.classList.remove('hidden');
        }
    },
    
    bindEvents() {
        Utils.EventDelegator.on('click', '[data-action="search"]', (e) => {
            e.preventDefault();
            this.searchPosts();
        });
        
        Utils.EventDelegator.on('click', '[data-action="like"]', (e, el) => {
            e.preventDefault();
            const postId = el.dataset.postId;
            if (postId) {
                this.handleLike(parseInt(postId), el);
            }
        });
        
        Utils.EventDelegator.on('click', '[data-action="view-post"]', (e, el) => {
            e.preventDefault();
            const postId = el.dataset.postId;
            if (postId) {
                Utils.redirectTo(`post.html?id=${postId}`);
            }
        });
        
        Utils.EventDelegator.on('click', '.filter-tab[data-type]', (e, el) => {
            e.preventDefault();
            document.querySelectorAll('.filter-tab').forEach(t => t.classList.remove('active'));
            el.classList.add('active');
            this.currentType = el.dataset.type || '';
            this.currentPage = 1;
            this.loadPosts();
        });
        
        Utils.EventDelegator.on('click', '[data-action="page"]', (e, el) => {
            e.preventDefault();
            const page = parseInt(el.dataset.page);
            if (page) {
                this.goToPage(page);
            }
        });
        
        Utils.EventDelegator.on('click', '[data-action="reload-posts"]', (e) => {
            e.preventDefault();
            this.loadPosts();
        });
        
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.searchPosts();
                }
            });
        }
    },
    
    async loadAnnouncements() {
        try {
            const response = await api.admin.getAnnouncements();
            const list = document.getElementById('announcementList');
            
            if (!list) return;
            
            if (response.data && response.data.length > 0) {
                list.innerHTML = response.data.slice(0, 5).map(ann => `
                    <li><a href="#" onclick="alert('标题：${ann.title}\\n\\n内容：${ann.content}'); return false;">${ann.title}</a></li>
                `).join('');
            } else {
                list.innerHTML = '<li style="color: #999;">暂无公告</li>';
            }
        } catch (error) {
            console.error('加载公告失败:', error);
        }
    },
    
    async loadPosts() {
        const container = document.getElementById('postsContainer');
        if (!container) return;
        
        container.innerHTML = '<div class="loading">加载中...</div>';
        
        try {
            const params = {
                page: this.currentPage,
                per_page: 10
            };
            
            if (this.currentType) {
                params.type = this.currentType;
            }
            
            if (this.currentKeyword) {
                params.keyword = this.currentKeyword;
            }
            
            const response = await api.posts.getList(params);
            
            if (response.data.posts.length === 0) {
                container.innerHTML = this.renderEmptyState();
            } else {
                container.innerHTML = response.data.posts.map(post => this.renderPostCard(post)).join('');
            }
            
            this.renderPagination(response.data);
        } catch (error) {
            container.innerHTML = this.renderErrorState(error.message);
        }
    },
    
    renderEmptyState() {
        return `
            <div class="empty-state">
                <div class="empty-icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                    </svg>
                </div>
                <h4>暂无内容</h4>
                <p>${this.currentKeyword ? '没有找到相关内容，换个关键词试试吧' : '还没有人发布内容，快来抢沙发吧！'}</p>
                <div class="empty-actions">
                    ${Utils.Auth.currentUser ? 
                        '<a href="publish.html" class="btn btn-primary">发布第一条</a>' : 
                        '<a href="login.html" class="btn btn-primary">登录发布</a><a href="register.html" class="btn btn-secondary">注册账号</a>'
                    }
                </div>
            </div>
        `;
    },
    
    renderErrorState(message) {
        return `
            <div class="empty-state">
                <div class="empty-icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="#ff4757" stroke-width="1.5">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="15" y1="9" x2="9" y2="15"></line>
                        <line x1="9" y1="9" x2="15" y2="15"></line>
                    </svg>
                </div>
                <h4>加载失败</h4>
                <p>${message}</p>
                <div class="empty-actions">
                    <button class="btn btn-primary" data-action="reload-posts">重新加载</button>
                    <a href="index.html" class="btn btn-secondary">返回首页</a>
                </div>
            </div>
        `;
    },
    
    renderPostCard(post) {
        const author = post.author || { nickname: '匿名用户', avatar: null };
        
        return `
            <div class="post-card">
                <div class="post-header">
                    <div class="post-author">
                        <div class="avatar">${Utils.getAvatarInitial(author.nickname)}</div>
                        <div class="post-author-info">
                            <h4>${author.nickname}</h4>
                            <span>${Utils.formatDate(post.created_at)}</span>
                        </div>
                    </div>
                    <span class="post-type-tag ${Utils.getPostTypeClass(post.post_type)}">${Utils.getPostTypeLabel(post.post_type)}</span>
                </div>
                <div class="post-content" data-action="view-post" data-post-id="${post.id}" style="cursor: pointer;">${Utils.escapeHtml(post.content)}</div>
                <div class="post-actions">
                    <button class="action-btn" data-action="like" data-post-id="${post.id}">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
                        </svg>
                        <span class="like-count">${post.like_count}</span>
                    </button>
                    <button class="action-btn" data-action="view-post" data-post-id="${post.id}">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                        </svg>
                        <span>${post.comment_count}</span>
                    </button>
                    <button class="action-btn" style="cursor: default;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                            <circle cx="12" cy="12" r="3"></circle>
                        </svg>
                        <span>${post.view_count}</span>
                    </button>
                </div>
            </div>
        `;
    },
    
    renderPagination(data) {
        const pagination = document.getElementById('pagination');
        if (!pagination) return;
        
        if (data.pages <= 1) {
            pagination.classList.add('hidden');
            return;
        }
        
        pagination.classList.remove('hidden');
        
        let html = `
            <button ${!data.has_prev ? 'disabled' : ''} data-action="page" data-page="${this.currentPage - 1}">上一页</button>
        `;
        
        const startPage = Math.max(1, this.currentPage - 2);
        const endPage = Math.min(data.pages, this.currentPage + 2);
        
        if (startPage > 1) {
            html += `<button data-action="page" data-page="1">1</button>`;
            if (startPage > 2) {
                html += `<button disabled>...</button>`;
            }
        }
        
        for (let i = startPage; i <= endPage; i++) {
            html += `<button class="${i === this.currentPage ? 'active' : ''}" data-action="page" data-page="${i}">${i}</button>`;
        }
        
        if (endPage < data.pages) {
            if (endPage < data.pages - 1) {
                html += `<button disabled>...</button>`;
            }
            html += `<button data-action="page" data-page="${data.pages}">${data.pages}</button>`;
        }
        
        html += `
            <button ${!data.has_next ? 'disabled' : ''} data-action="page" data-page="${this.currentPage + 1}">下一页</button>
        `;
        
        pagination.innerHTML = html;
    },
    
    goToPage(page) {
        this.currentPage = page;
        this.loadPosts();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },
    
    searchPosts() {
        const searchInput = document.getElementById('searchInput');
        if (!searchInput) return;
        
        this.currentKeyword = searchInput.value.trim();
        this.currentPage = 1;
        this.loadPosts();
    },
    
    async handleLike(postId, button) {
        if (!Utils.Auth.requireLogin('likeModal')) {
            return;
        }
        
        try {
            const response = await api.posts.toggleLike(postId);
            
            if (response.data.liked) {
                button.classList.add('liked');
            } else {
                button.classList.remove('liked');
            }
            
            button.querySelector('.like-count').textContent = response.data.like_count;
        } catch (error) {
            Utils.showToast(error.message, 'error');
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    IndexPage.init();
});
