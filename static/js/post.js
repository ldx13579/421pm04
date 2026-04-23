const PostPage = {
    postId: null,
    postData: null,
    
    async init() {
        this.postId = Utils.getQueryParam('id');
        
        if (!this.postId) {
            this.renderPostNotFound();
            return;
        }
        
        await Utils.Auth.check();
        Utils.Navigation.updateNav();
        
        this.bindEvents();
        await this.loadPost();
    },
    
    bindEvents() {
        Utils.EventDelegator.on('click', '[data-action="like"]', (e, el) => {
            e.preventDefault();
            this.handleLike();
        });
        
        Utils.EventDelegator.on('click', '[data-action="submit-comment"]', (e, el) => {
            e.preventDefault();
            this.submitComment();
        });
        
        Utils.EventDelegator.on('click', '[data-action="reload-post"]', (e, el) => {
            e.preventDefault();
            this.loadPost();
        });
        
        Utils.EventDelegator.on('click', '[data-action="reload-comments"]', (e, el) => {
            e.preventDefault();
            this.loadComments();
        });
        
        Utils.EventDelegator.on('click', '[data-action="report-post"]', (e, el) => {
            e.preventDefault();
            this.openReportModal();
        });
        
        Utils.EventDelegator.on('click', '[data-action="submit-report"]', (e, el) => {
            e.preventDefault();
            this.submitReport();
        });
        
        Utils.EventDelegator.on('click', '.reason-option', (e, el) => {
            const radio = el.querySelector('input[type="radio"]');
            if (radio) {
                radio.checked = true;
            }
            document.querySelectorAll('.reason-option').forEach(opt => opt.classList.remove('selected'));
            el.classList.add('selected');
        });
    },
    
    renderPostNotFound() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        mainContent.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="15" y1="9" x2="9" y2="15"></line>
                        <line x1="9" y1="9" x2="15" y2="15"></line>
                    </svg>
                </div>
                <h4>帖子不存在</h4>
                <p>您访问的帖子可能已被删除或不存在</p>
                <div class="empty-actions">
                    <a href="index.html" class="btn btn-primary">返回首页</a>
                </div>
            </div>
        `;
    },
    
    async loadPost() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        try {
            const response = await api.posts.getById(this.postId);
            this.postData = response.data;
            
            this.renderPostPage();
            
        } catch (error) {
            mainContent.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="#ff4757" stroke-width="1.5">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="15" y1="9" x2="9" y2="15"></line>
                            <line x1="9" y1="9" x2="15" y2="15"></line>
                        </svg>
                    </div>
                    <h4>加载失败</h4>
                    <p>${error.message}</p>
                    <div class="empty-actions">
                        <button class="btn btn-primary" data-action="reload-post">重新加载</button>
                        <a href="index.html" class="btn btn-secondary">返回首页</a>
                    </div>
                </div>
            `;
        }
    },
    
    renderPostPage() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        const author = this.postData.author || { nickname: '匿名用户', avatar: null };
        
        mainContent.innerHTML = `
            <div id="postDetail" class="content-card" style="margin-bottom: 20px;">
                <div class="post-header">
                    <div class="post-author">
                        <div class="avatar">${Utils.getAvatarInitial(author.nickname)}</div>
                        <div class="post-author-info">
                            <h4>${author.nickname}</h4>
                            <span>${Utils.formatDate(this.postData.created_at)}</span>
                        </div>
                    </div>
                    <span class="post-type-tag ${Utils.getPostTypeClass(this.postData.post_type)}">${Utils.getPostTypeLabel(this.postData.post_type)}</span>
                </div>
                <div class="post-content" style="font-size: 16px; margin-bottom: 25px;">${Utils.escapeHtml(this.postData.content)}</div>
                <div class="post-actions" style="justify-content: space-between;">
                    <div style="display: flex; gap: 20px;">
                        <button class="action-btn" data-action="like" id="likeBtn">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
                            </svg>
                            <span id="likeCount">${this.postData.like_count}</span>
                        </button>
                        <span class="action-btn" style="cursor: default;">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                            <span>${this.postData.comment_count}</span>
                        </span>
                        <span class="action-btn" style="cursor: default;">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                                <circle cx="12" cy="12" r="3"></circle>
                            </svg>
                            <span>${this.postData.view_count}</span>
                        </span>
                    </div>
                    <div style="display: flex; gap: 10px;">
                        ${Utils.Auth.currentUser ? `
                            <button class="report-btn" data-action="report-post">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M12 9v4"></path>
                                    <path d="M12 17h.01"></path>
                                    <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
                                </svg>
                                举报
                            </button>
                        ` : ''}
                        <a href="index.html" class="btn btn-secondary btn-small">返回列表</a>
                    </div>
                </div>
            </div>
            
            <div class="content-card">
                <h3 style="margin-bottom: 20px; color: #333;">发表评论</h3>
                ${Utils.Auth.currentUser ? `
                    <div class="comment-input">
                        <textarea id="commentContent" placeholder="写下你的评论..."></textarea>
                        <div style="display: flex; flex-direction: column; gap: 10px;">
                            <label class="checkbox-group" style="margin: 0;">
                                <input type="checkbox" id="commentAnonymous">
                                <span>匿名评论</span>
                            </label>
                            <button class="btn btn-primary" data-action="submit-comment">发布</button>
                        </div>
                    </div>
                ` : `
                    <div class="empty-state" style="padding: 24px; margin: 0;">
                        <div class="empty-icon" style="width: 50px; height: 50px; margin-bottom: 10px;">
                            <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                        </div>
                        <h4 style="font-size: 16px; margin-bottom: 8px;">登录后才能评论</h4>
                        <p style="margin-bottom: 15px;">登录后可以发表你的看法，和大家互动交流</p>
                        <div class="empty-actions">
                            <a href="login.html" class="btn btn-primary btn-small">立即登录</a>
                            <a href="register.html" class="btn btn-secondary btn-small">注册账号</a>
                        </div>
                    </div>
                `}
            </div>
            
            <div class="content-card" style="margin-top: 20px;">
                <h3 style="margin-bottom: 20px; color: #333;">评论列表</h3>
                <div id="commentsList">
                    <div class="loading">加载中...</div>
                </div>
            </div>
        `;
        
        this.loadComments();
    },
    
    async loadComments() {
        const container = document.getElementById('commentsList');
        if (!container) return;
        
        try {
            const response = await api.posts.getComments(this.postId);
            
            if (response.data.length === 0) {
                container.innerHTML = `
                    <div class="empty-state" style="padding: 32px; margin: 0;">
                        <div class="empty-icon" style="width: 60px; height: 60px; margin-bottom: 15px;">
                            <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                        </div>
                        <h4>暂无评论</h4>
                        <p>${Utils.Auth.currentUser ? '快来抢沙发，发表第一条评论吧！' : '登录后可以发表评论'}</p>
                        ${Utils.Auth.currentUser ? `
                            <div class="empty-actions">
                                <a href="#commentContent" class="btn btn-primary">发表评论</a>
                            </div>
                        ` : `
                            <div class="empty-actions">
                                <a href="login.html" class="btn btn-primary">登录评论</a>
                            </div>
                        `}
                    </div>
                `;
            } else {
                container.innerHTML = response.data.map(comment => {
                    const author = comment.author || { nickname: '匿名用户' };
                    return `
                        <div class="comment-card">
                            <div class="comment-header">
                                <div class="comment-author">
                                    <div class="avatar">${Utils.getAvatarInitial(author.nickname)}</div>
                                    <span>${author.nickname}</span>
                                </div>
                                <span class="comment-time">${Utils.formatDate(comment.created_at)}</span>
                            </div>
                            <div class="comment-content">${Utils.escapeHtml(comment.content)}</div>
                        </div>
                    `;
                }).join('');
            }
        } catch (error) {
            container.innerHTML = `
                <div class="empty-state" style="padding: 24px; margin: 0;">
                    <div class="empty-icon" style="width: 50px; height: 50px; margin-bottom: 10px;">
                        <svg viewBox="0 0 24 24" fill="none" stroke="#ff4757" stroke-width="1.5">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="15" y1="9" x2="9" y2="15"></line>
                            <line x1="9" y1="9" x2="15" y2="15"></line>
                        </svg>
                    </div>
                    <h4 style="font-size: 16px;">加载评论失败</h4>
                    <p>${error.message}</p>
                    <div class="empty-actions">
                        <button class="btn btn-primary btn-small" data-action="reload-comments">重新加载</button>
                    </div>
                </div>
            `;
        }
    },
    
    openReportModal() {
        if (!Utils.Auth.requireLogin('loginModal')) {
            return;
        }
        
        document.querySelectorAll('.reason-option').forEach(opt => opt.classList.remove('selected'));
        const radios = document.querySelectorAll('input[name="reportReason"]');
        radios.forEach(radio => radio.checked = false);
        
        const description = document.getElementById('reportDescription');
        if (description) description.value = '';
        
        Utils.Modal.open('reportModal');
    },
    
    async submitReport() {
        const selectedReason = document.querySelector('input[name="reportReason"]:checked');
        
        if (!selectedReason) {
            Utils.showToast('请选择举报原因', 'error');
            return;
        }
        
        const reason = selectedReason.value;
        const description = document.getElementById('reportDescription')?.value?.trim();
        
        try {
            await api.user.createReport({
                report_type: 'post',
                target_id: parseInt(this.postId),
                reason: reason,
                description: description
            });
            
            Utils.showToast('举报已提交，感谢您的反馈', 'success');
            Utils.Modal.close('reportModal');
            
        } catch (error) {
            Utils.showToast(error.message, 'error');
        }
    },
    
    async handleLike() {
        if (!Utils.Auth.requireLogin('loginModal')) {
            return;
        }
        
        try {
            const response = await api.posts.toggleLike(this.postId);
            const likeBtn = document.getElementById('likeBtn');
            const likeCount = document.getElementById('likeCount');
            
            if (response.data.liked) {
                likeBtn.classList.add('liked');
            } else {
                likeBtn.classList.remove('liked');
            }
            
            likeCount.textContent = response.data.like_count;
        } catch (error) {
            Utils.showToast(error.message, 'error');
        }
    },
    
    async submitComment() {
        if (!Utils.Auth.requireLogin('loginModal')) {
            return;
        }
        
        const content = document.getElementById('commentContent').value.trim();
        const isAnonymous = document.getElementById('commentAnonymous').checked;
        
        if (!content) {
            Utils.showToast('请输入评论内容', 'error');
            return;
        }
        
        try {
            const response = await api.comments.create({
                post_id: parseInt(this.postId),
                content: content,
                is_anonymous: isAnonymous
            });
            
            Utils.showToast(response.message, 'success');
            document.getElementById('commentContent').value = '';
            document.getElementById('commentAnonymous').checked = false;
            
            await this.loadComments();
            
            const commentsList = document.getElementById('commentsList');
            if (commentsList) {
                Utils.scrollToElement('#commentsList');
                
                const comments = commentsList.querySelectorAll('.comment-card');
                if (comments.length > 0) {
                    const lastComment = comments[comments.length - 1];
                    lastComment.style.backgroundColor = '#f0f2ff';
                    setTimeout(() => {
                        lastComment.style.transition = 'background-color 0.5s';
                        lastComment.style.backgroundColor = '';
                    }, 100);
                }
            }
            
        } catch (error) {
            Utils.showToast(error.message, 'error');
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    PostPage.init();
});
