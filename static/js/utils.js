const Utils = {
    showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.remove();
        }, 3000);
    },
    
    formatDate(dateStr) {
        const date = new Date(dateStr);
        const now = new Date();
        const diff = now - date;
        
        if (diff < 60000) {
            return '刚刚';
        }
        if (diff < 3600000) {
            return Math.floor(diff / 60000) + '分钟前';
        }
        if (diff < 86400000) {
            return Math.floor(diff / 3600000) + '小时前';
        }
        if (diff < 604800000) {
            return Math.floor(diff / 86400000) + '天前';
        }
        
        return date.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    
    getPostTypeLabel(type) {
        const labels = {
            'confession': '表白',
            'wish': '祝福',
            'tucao': '吐槽'
        };
        return labels[type] || type;
    },
    
    getPostTypeClass(type) {
        const classes = {
            'confession': 'post-type-confession',
            'wish': 'post-type-wish',
            'tucao': 'post-type-tucao'
        };
        return classes[type] || '';
    },
    
    getStatusLabel(status) {
        const labels = {
            'pending': '待审核',
            'approved': '已通过',
            'rejected': '已拒绝'
        };
        return labels[status] || status;
    },
    
    getStatusClass(status) {
        const classes = {
            'pending': 'status-pending',
            'approved': 'status-approved',
            'rejected': 'status-rejected'
        };
        return classes[status] || '';
    },
    
    getAvatarInitial(name) {
        return name ? name.charAt(0).toUpperCase() : '?';
    },
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },
    
    getQueryParam(name) {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get(name);
    },
    
    redirectTo(url) {
        window.location.href = url;
    },
    
    scrollToElement(element, behavior = 'smooth') {
        if (!element) return;
        
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element) {
            element.scrollIntoView({
                behavior: behavior,
                block: 'start'
            });
        }
    },
    
    scrollToBottom(element, behavior = 'smooth') {
        if (!element) return;
        
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element) {
            element.scrollTo({
                top: element.scrollHeight,
                behavior: behavior
            });
        }
    },
    
    Modal: {
        init() {
            document.addEventListener('click', (e) => {
                const modal = e.target.closest('.modal');
                if (modal && e.target === modal) {
                    this.close(modal.id);
                }
            });
            
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape') {
                    const openModal = document.querySelector('.modal:not(.hidden)');
                    if (openModal) {
                        this.close(openModal.id);
                    }
                }
            });
        },
        
        open(modalId) {
            const modal = document.getElementById(modalId);
            if (modal) {
                modal.classList.remove('hidden');
                document.body.style.overflow = 'hidden';
            }
        },
        
        close(modalId) {
            const modal = document.getElementById(modalId);
            if (modal) {
                modal.classList.add('hidden');
                document.body.style.overflow = '';
            }
        },
        
        closeAll() {
            document.querySelectorAll('.modal').forEach(modal => {
                modal.classList.add('hidden');
            });
            document.body.style.overflow = '';
        }
    },
    
    Auth: {
        currentUser: null,
        userType: null,
        
        async check() {
            try {
                const response = await api.auth.getCurrentUser();
                this.currentUser = response.user;
                this.userType = response.user_type;
                return response;
            } catch (error) {
                this.currentUser = null;
                this.userType = null;
                return null;
            }
        },
        
        async logout() {
            try {
                await api.auth.logout();
                this.currentUser = null;
                this.userType = null;
                return true;
            } catch (error) {
                return false;
            }
        },
        
        requireLogin(modalId = 'loginModal') {
            if (!this.currentUser) {
                if (modalId && document.getElementById(modalId)) {
                    Utils.Modal.open(modalId);
                }
                return false;
            }
            return true;
        }
    },
    
    Navigation: {
        updateNav(navBarId = 'navBar') {
            const navBar = document.getElementById(navBarId);
            if (!navBar) return;
            
            if (Utils.Auth.userType === 'admin') {
                navBar.innerHTML = `
                    <a href="admin.html">管理后台</a>
                    <button class="btn btn-danger btn-small" data-action="logout">退出</button>
                `;
            } else if (Utils.Auth.currentUser) {
                navBar.innerHTML = `
                    <a href="index.html">首页</a>
                    <a href="publish.html">发布</a>
                    <a href="profile.html">个人中心</a>
                    <button class="btn btn-danger btn-small" data-action="logout">退出</button>
                `;
            } else {
                navBar.innerHTML = `
                    <a href="index.html">首页</a>
                    <a href="publish.html" class="btn-disabled" title="请先登录后再发布内容">发布</a>
                    <a href="profile.html" class="btn-disabled" title="请先登录后查看个人中心">个人中心</a>
                    <a href="login.html" class="btn btn-primary btn-small">登录</a>
                `;
            }
        }
    },
    
    EventDelegator: {
        handlers: {},
        
        on(eventType, selector, handler) {
            const key = `${eventType}_${selector}`;
            
            if (!this.handlers[key]) {
                this.handlers[key] = [];
                document.addEventListener(eventType, (e) => {
                    const target = e.target.closest(selector);
                    if (target) {
                        this.handlers[key].forEach(h => h.call(target, e, target));
                    }
                });
            }
            
            this.handlers[key].push(handler);
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    Utils.Modal.init();
    
    Utils.EventDelegator.on('click', '[data-action="logout"]', async (e) => {
        e.preventDefault();
        const success = await Utils.Auth.logout();
        if (success) {
            Utils.showToast('已退出登录', 'success');
            setTimeout(() => {
                window.location.reload();
            }, 500);
        } else {
            Utils.showToast('退出失败', 'error');
        }
    });
    
    Utils.EventDelegator.on('click', '[data-modal-close]', (e) => {
        e.preventDefault();
        const modalId = e.target.getAttribute('data-modal-close');
        if (modalId) {
            Utils.Modal.close(modalId);
        }
    });
});

const showToast = Utils.showToast;
const formatDate = Utils.formatDate;
const getPostTypeLabel = Utils.getPostTypeLabel;
const getPostTypeClass = Utils.getPostTypeClass;
const getStatusLabel = Utils.getStatusLabel;
const getStatusClass = Utils.getStatusClass;
const getAvatarInitial = Utils.getAvatarInitial;
const escapeHtml = Utils.escapeHtml;
const getQueryParam = Utils.getQueryParam;
const redirectTo = Utils.redirectTo;
