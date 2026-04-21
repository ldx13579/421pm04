const ProfilePage = {
    currentTab: 'posts',
    
    async init() {
        this.bindEvents();
        
        try {
            const response = await Utils.Auth.check();
            
            if (Utils.Auth.userType === 'admin') {
                Utils.Navigation.updateNav();
                this.renderAdminPage();
                return;
            }
            
            Utils.Navigation.updateNav();
            this.renderUserPage();
            
        } catch (error) {
            this.renderNotLoggedInPage();
        }
    },
    
    bindEvents() {
        Utils.EventDelegator.on('click', '.admin-tab[data-tab]', (e, el) => {
            e.preventDefault();
            document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
            el.classList.add('active');
            this.currentTab = el.dataset.tab;
            this.loadTabContent();
        });
        
        Utils.EventDelegator.on('click', '[data-action="view-post"]', (e, el) => {
            e.preventDefault();
            const postId = el.dataset.postId;
            if (postId) {
                Utils.redirectTo(`post.html?id=${postId}`);
            }
        });
        
        Utils.EventDelegator.on('click', '[data-action="reload-posts"]', (e) => {
            e.preventDefault();
            this.loadMyPosts();
        });
        
        Utils.EventDelegator.on('click', '[data-action="reload-comments"]', (e) => {
            e.preventDefault();
            this.loadMyComments();
        });
        
        this.initForms();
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
                <h4>需要登录才能访问</h4>
                <p>登录后可以查看您发布的帖子、评论记录，以及管理个人资料</p>
                <div class="empty-actions">
                    <a href="login.html" class="btn btn-primary">立即登录</a>
                    <a href="register.html" class="btn btn-secondary">注册账号</a>
                    <a href="index.html" class="btn btn-secondary">返回首页</a>
                </div>
            </div>
        `;
    },
    
    renderAdminPage() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        const user = Utils.Auth.currentUser;
        mainContent.innerHTML = `
            <div class="content-card">
                <div class="profile-header">
                    <div class="profile-avatar">${Utils.getAvatarInitial(user.username)}</div>
                    <div class="profile-info">
                        <h2>${user.username}</h2>
                        <p>管理员账号</p>
                        <p>创建时间：${user.created_at}</p>
                        ${user.last_login ? `<p>上次登录：${user.last_login}</p>` : ''}
                    </div>
                </div>
            </div>
            <div class="content-card" style="margin-top: 20px;">
                <div class="empty-state" style="padding: 24px;">
                    <div class="empty-icon" style="width: 60px; height: 60px; margin-bottom: 10px;">
                        <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                            <rect x="3" y="3" width="7" height="7"></rect>
                            <rect x="14" y="3" width="7" height="7"></rect>
                            <rect x="14" y="14" width="7" height="7"></rect>
                            <rect x="3" y="14" width="7" height="7"></rect>
                        </svg>
                    </div>
                    <h4>管理员功能</h4>
                    <p>进入管理后台可进行用户管理、内容审核、公告发布等操作</p>
                    <div class="empty-actions" style="margin-top: 15px;">
                        <a href="admin.html" class="btn btn-primary">进入管理后台</a>
                    </div>
                </div>
            </div>
        `;
    },
    
    renderUserPage() {
        const mainContent = document.getElementById('mainContent');
        if (!mainContent) return;
        
        const user = Utils.Auth.currentUser;
        
        mainContent.innerHTML = `
            <div class="content-card" id="profileContent">
                <div class="profile-header">
                    <div class="profile-avatar">${Utils.getAvatarInitial(user.nickname || user.username)}</div>
                    <div class="profile-info">
                        <h2>${user.nickname || user.username}</h2>
                        <p>用户名：${user.username}</p>
                        <p>邮箱：${user.email}</p>
                        ${user.gender ? `<p>性别：${user.gender === 'male' ? '男' : user.gender === 'female' ? '女' : '其他'}</p>` : ''}
                        ${user.bio ? `<p>简介：${user.bio}</p>` : ''}
                        <p>注册时间：${user.created_at}</p>
                        <div class="stats-row">
                            <div class="stat-box">
                                <div class="num">${user.is_banned ? '已封禁' : '正常'}</div>
                                <div class="lbl">账号状态</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="admin-tabs" id="profileTabs" style="margin-top: 20px; display: flex;">
                <button class="admin-tab active" data-tab="posts">我的帖子</button>
                <button class="admin-tab" data-tab="comments">我的评论</button>
                <button class="admin-tab" data-tab="edit">编辑资料</button>
                <button class="admin-tab" data-tab="password">修改密码</button>
            </div>
            
            <div id="tabContent" style="margin-top: 20px;"></div>
        `;
        
        this.loadTabContent();
    },
    
    async loadTabContent() {
        if (this.currentTab === 'posts') {
            await this.loadMyPosts();
        } else if (this.currentTab === 'comments') {
            await this.loadMyComments();
        } else if (this.currentTab === 'edit') {
            this.openEditModal();
        } else if (this.currentTab === 'password') {
            this.openPasswordModal();
        }
    },
    
    async loadMyPosts() {
        const tabContent = document.getElementById('tabContent');
        if (!tabContent) return;
        
        tabContent.innerHTML = '<div class="content-card loading">加载中...</div>';
        
        try {
            const response = await api.posts.getMyPosts({ per_page: 50 });
            
            if (response.data.posts.length === 0) {
                tabContent.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                                <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                                <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                            </svg>
                        </div>
                        <h4>暂无发布的帖子</h4>
                        <p>去发布一条表白或祝福吧，勇敢表达你的心意！</p>
                        <div class="empty-actions">
                            <a href="publish.html" class="btn btn-primary">去发布</a>
                            <a href="index.html" class="btn btn-secondary">随便看看</a>
                        </div>
                    </div>
                `;
            } else {
                tabContent.innerHTML = response.data.posts.map(post => `
                    <div class="post-card">
                        <div class="post-header">
                            <span class="post-type-tag ${Utils.getPostTypeClass(post.post_type)}">${Utils.getPostTypeLabel(post.post_type)}</span>
                            <span style="color: #999; font-size: 13px;">${Utils.formatDate(post.created_at)}</span>
                        </div>
                        <div class="post-content" data-action="view-post" data-post-id="${post.id}" style="cursor: pointer;">${Utils.escapeHtml(post.content.substring(0, 200))}${post.content.length > 200 ? '...' : ''}</div>
                        <div class="post-actions">
                            <span style="color: #999; font-size: 13px;">
                                👍 ${post.like_count} &nbsp; 💬 ${post.comment_count} &nbsp; 👁 ${post.view_count}
                            </span>
                            <span style="margin-left: auto;">
                                <span class="status-badge ${Utils.getStatusClass(post.status)}">${Utils.getStatusLabel(post.status)}</span>
                            </span>
                        </div>
                    </div>
                `).join('');
            }
        } catch (error) {
            tabContent.innerHTML = `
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
                        <button class="btn btn-primary" data-action="reload-posts">重新加载</button>
                        <a href="index.html" class="btn btn-secondary">返回首页</a>
                    </div>
                </div>
            `;
        }
    },
    
    async loadMyComments() {
        const tabContent = document.getElementById('tabContent');
        if (!tabContent) return;
        
        tabContent.innerHTML = '<div class="content-card loading">加载中...</div>';
        
        try {
            const response = await api.comments.getMyComments({ per_page: 50 });
            
            if (response.data.comments.length === 0) {
                tabContent.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="#667eea" stroke-width="1.5">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                        </div>
                        <h4>暂无评论</h4>
                        <p>去帖子下面发表你的看法，和大家互动吧！</p>
                        <div class="empty-actions">
                            <a href="index.html" class="btn btn-primary">去逛逛</a>
                        </div>
                    </div>
                `;
            } else {
                tabContent.innerHTML = response.data.comments.map(comment => `
                    <div class="post-card">
                        <div class="post-header">
                            <span style="color: #999; font-size: 13px;">${Utils.formatDate(comment.created_at)}</span>
                            <span class="status-badge ${Utils.getStatusClass(comment.status)}">${Utils.getStatusLabel(comment.status)}</span>
                        </div>
                        <div class="post-content" data-action="view-post" data-post-id="${comment.post_id}" style="cursor: pointer;">${Utils.escapeHtml(comment.content)}</div>
                        <p style="color: #666; font-size: 13px; margin-top: 10px;">
                            <a href="post.html?id=${comment.post_id}" style="color: #667eea; text-decoration: none;">查看原帖子 →</a>
                        </p>
                    </div>
                `).join('');
            }
        } catch (error) {
            tabContent.innerHTML = `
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
                        <button class="btn btn-primary" data-action="reload-comments">重新加载</button>
                        <a href="index.html" class="btn btn-secondary">返回首页</a>
                    </div>
                </div>
            `;
        }
    },
    
    openEditModal() {
        const user = Utils.Auth.currentUser;
        if (!user) return;
        
        const editNickname = document.getElementById('editNickname');
        const editGender = document.getElementById('editGender');
        const editBio = document.getElementById('editBio');
        
        if (editNickname) editNickname.value = user.nickname || '';
        if (editGender) editGender.value = user.gender || '';
        if (editBio) editBio.value = user.bio || '';
        
        Utils.Modal.open('editModal');
    },
    
    openPasswordModal() {
        const oldPassword = document.getElementById('oldPassword');
        const newPassword = document.getElementById('newPassword');
        const confirmNewPassword = document.getElementById('confirmNewPassword');
        
        if (oldPassword) oldPassword.value = '';
        if (newPassword) newPassword.value = '';
        if (confirmNewPassword) confirmNewPassword.value = '';
        
        Utils.Modal.open('passwordModal');
    },
    
    initForms() {
        const editForm = document.getElementById('editForm');
        if (editForm) {
            editForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const data = {};
                const nickname = document.getElementById('editNickname')?.value?.trim();
                const gender = document.getElementById('editGender')?.value;
                const bio = document.getElementById('editBio')?.value?.trim();
                
                if (nickname) data.nickname = nickname;
                if (gender) data.gender = gender;
                data.bio = bio || '';
                
                try {
                    const response = await api.auth.updateProfile(data);
                    Utils.Auth.currentUser = response.user;
                    Utils.showToast(response.message, 'success');
                    Utils.Modal.close('editModal');
                    this.resetToPostsTab();
                    this.renderUserPage();
                    
                } catch (error) {
                    Utils.showToast(error.message, 'error');
                }
            });
        }
        
        const passwordForm = document.getElementById('passwordForm');
        if (passwordForm) {
            passwordForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const oldPassword = document.getElementById('oldPassword')?.value;
                const newPassword = document.getElementById('newPassword')?.value;
                const confirmNewPassword = document.getElementById('confirmNewPassword')?.value;
                
                if (newPassword !== confirmNewPassword) {
                    Utils.showToast('两次输入的新密码不一致', 'error');
                    return;
                }
                
                if (newPassword.length < 6) {
                    Utils.showToast('新密码至少需要6位', 'error');
                    return;
                }
                
                try {
                    const response = await api.auth.changePassword({
                        old_password: oldPassword,
                        new_password: newPassword
                    });
                    Utils.showToast(response.message, 'success');
                    Utils.Modal.close('passwordModal');
                    this.resetToPostsTab();
                    
                } catch (error) {
                    Utils.showToast(error.message, 'error');
                }
            });
        }
    },
    
    resetToPostsTab() {
        document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
        const postsTab = document.querySelector('.admin-tab[data-tab="posts"]');
        if (postsTab) {
            postsTab.classList.add('active');
            this.currentTab = 'posts';
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    ProfilePage.init();
});
