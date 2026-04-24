const PublishPage = {
    async init() {
        this.bindEvents();
        
        try {
            await Utils.Auth.check();
            Utils.Navigation.updateNav();
            this.renderPublishPage();
            
        } catch (error) {
            this.renderNotLoggedInPage();
        }
    },
    
    bindEvents() {
        const form = document.getElementById('publishForm');
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.submitForm();
            });
        }
        
        const contentInput = document.getElementById('content');
        if (contentInput) {
            contentInput.addEventListener('input', () => {
                this.updateCharCount();
            });
        }
    },
    
    renderNotLoggedInPage() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        mainContent.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                        <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                    </svg>
                </div>
                <h4>需要登录才能发布</h4>
                <p>登录后可以发布表白、祝福、吐槽，勇敢表达你的心意！</p>
                <div class="empty-actions">
                    <a href="login.html" class="btn btn-primary">立即登录</a>
                    <a href="register.html" class="btn btn-secondary">注册账号</a>
                    <a href="index.html" class="btn btn-secondary">随便看看</a>
                </div>
            </div>
        `;
    },
    
    renderPublishPage() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        const user = Utils.Auth.currentUser;
        
        mainContent.innerHTML = `
            <div class="main-content" style="grid-template-columns: 1fr 350px;">
                <div class="content-card">
                    <h2 style="margin-bottom: 25px; color: #333;">发布内容</h2>
                    
                    <form id="publishForm">
                        <div class="form-group">
                            <label>内容类型</label>
                            <div style="display: flex; gap: 20px; margin-top: 10px; flex-wrap: wrap;">
                                <label class="checkbox-group">
                                    <input type="radio" name="post_type" value="confession" checked>
                                    <span>表白</span>
                                </label>
                                <label class="checkbox-group">
                                    <input type="radio" name="post_type" value="wish">
                                    <span>祝福</span>
                                </label>
                                <label class="checkbox-group">
                                    <input type="radio" name="post_type" value="tucao">
                                    <span>吐槽</span>
                                </label>
                            </div>
                        </div>
                        
                        <div class="form-group">
                            <label for="content">内容</label>
                            <textarea id="content" name="content" placeholder="写下你想说的话..." required></textarea>
                            <p style="color: #999; font-size: 13px; margin-top: 5px;">
                                字数：<span id="charCount">0</span>/500
                            </p>
                        </div>
                        
                        <div class="form-group">
                            <label class="checkbox-group">
                                <input type="checkbox" id="isAnonymous">
                                <span>匿名发布</span>
                            </label>
                        </div>
                        
                        <div style="display: flex; gap: 15px;">
                            <button type="submit" class="btn btn-primary">发布</button>
                            <button type="reset" class="btn btn-secondary">重置</button>
                        </div>
                    </form>
                </div>
                
                <div class="sidebar">
                    <div class="sidebar-card">
                        <h3>我的信息</h3>
                        <div class="profile-header" style="margin-bottom: 0; gap: 15px;">
                            <div class="profile-avatar" style="width: 60px; height: 60px; font-size: 24px;">
                                ${Utils.getAvatarInitial(user.nickname || user.username)}
                            </div>
                            <div>
                                <h3 style="margin-bottom: 5px;">${user.nickname || user.username}</h3>
                                <p style="color: #666; font-size: 13px;">${user.email}</p>
                            </div>
                        </div>
                    </div>
                    
                    <div class="sidebar-card">
                        <h3>发布须知</h3>
                        <ul style="list-style: none; color: #666; font-size: 14px; line-height: 2;">
                            <li>✓ 请发布积极健康的内容</li>
                            <li>✓ 禁止发布辱骂、诽谤等不良信息</li>
                            <li>✓ 禁止发布广告、推广信息</li>
                            <li>✓ 违规内容将被删除</li>
                            <li>✓ 严重违规将封禁账号</li>
                        </ul>
                    </div>
                    
                    <div class="sidebar-card">
                        <h3>内容类型说明</h3>
                        <div style="color: #666; font-size: 14px; line-height: 2;">
                            <p><span class="post-type-tag post-type-confession">表白</span> 向喜欢的人表白</p>
                            <p><span class="post-type-tag post-type-wish">祝福</span> 送出美好祝福</p>
                            <p><span class="post-type-tag post-type-tucao">吐槽</span> 说出你的心声</p>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        this.bindEvents();
    },
    
    updateCharCount() {
        const contentInput = document.getElementById('content');
        const charCount = document.getElementById('charCount');
        
        if (!contentInput || !charCount) return;
        
        const length = contentInput.value.length;
        charCount.textContent = length;
        
        if (length > 500) {
            charCount.style.color = '#ff4757';
        } else {
            charCount.style.color = '#999';
        }
    },
    
    async submitForm() {
        const content = document.getElementById('content')?.value?.trim();
        const postTypeInput = document.querySelector('input[name="post_type"]:checked');
        const isAnonymous = document.getElementById('isAnonymous')?.checked;
        
        if (!content) {
            Utils.showToast('请输入内容', 'error');
            return;
        }
        
        if (content.length > 500) {
            Utils.showToast('内容不能超过500字', 'error');
            return;
        }
        
        const postType = postTypeInput ? postTypeInput.value : 'confession';
        
        try {
            const response = await api.posts.create({
                content: content,
                post_type: postType,
                is_anonymous: isAnonymous || false
            });
            
            Utils.showToast(response.message, 'success');
            
            setTimeout(() => {
                Utils.redirectTo('index.html');
            }, 500);
        } catch (error) {
            Utils.showToast(error.message, 'error');
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    PublishPage.init();
});
